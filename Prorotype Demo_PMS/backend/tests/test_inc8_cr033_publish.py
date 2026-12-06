"""CR-033 (decision 0035 B5, B4, B8, C1, C2): Publish from its confirm box. People still without a level (Pre-Normalized) no
longer block publish: the command gives them No Change 0% with the reason Corporate HR typed (BR-24.2), in the same
transaction, then publishes. The campus has no level yet → one level No Change for the campus; it has one → No Change for
each late entry on his own (DR-25). The only block left is BR-44.5 (people waiting for the L1 within the latest date).
The board carries the numbers of the box (counts, never codes), people by the guideline as whole numbers, "campus" words."""
import datetime as dt
from decimal import Decimal

import pytest
from inc8_helpers import CHR_004, apply_pool, board, go, late, login, member, ok, publish, sheet
from sqlalchemy import select

from app.data.norm_tables import NormalizationRecord
from app.scenarios import yearend_l1_steps as steps

D = Decimal
KEEP = 'Điểm campus sát bell curve chuẩn, giữ nguyên'


def _records(db, cycle_id: int) -> list[NormalizationRecord]:
    return list(db.scalars(select(NormalizationRecord).where(NormalizationRecord.cycle_id == cycle_id)))


@pytest.mark.br('BR-24.2', 'BR-44.4')
@pytest.mark.req('DR-25', 'PM-34')
def test_publish_without_any_level_needs_a_reason_then_keeps_every_score(client, db):
    """C01 on 16/12: 19 people, nobody has a level. The box says 19 / 0 with a level / 19 without; publish without a reason →
    BR-24.2 on the field, nothing written; with the reason → one campus record No Change (round 1, that reason), every
    person Published with final score = score before normalization, the record Confirmed; history: one level row."""
    late(db)
    h = login(client, CHR_004)
    b = board(client, h, 'C01')
    info = b['publish_info']
    assert (info['people'], info['normalized'], info['pending'], info['pool_level'], info['waiting'], info['block']) == (19, 0, 19, None, 0, None)
    assert info['no_change'] == {'level_code': 'NL-000', 'name': 'No Change', 'pct': '0.0000'}
    assert {'open_publish', 'publish'} <= set(b['allowed_actions'])
    for bad in (None, '   '):
        r = publish(client, h, 'C01', bad)
        assert r.status_code == 409 and r.json()['code'] == 'BR-24.2' and 'reason' in r.json()['fields'], r.text
    assert _records(db, b['cycle_id']) == [] and board(client, h, 'C01')['cycle_status'] == 'Normalization'
    out = ok(publish(client, h, 'C01', KEEP, b['revision']))           # the revision is checked once, before No Change
    assert out['cycle_status'] == 'Published' and {m['status'] for m in out['members']} == {'Published'}
    recs = _records(db, b['cycle_id'])
    assert [(r.scope_type, r.level_code, r.reason, r.round_no, r.status) for r in recs] == [('Pool', 'NL-000', KEEP, 1, 'Confirmed')]
    gs = sheet(db, 'EMP-022')
    assert (D(gs.norm_pct), gs.final_score, gs.final_level) == (D(0), gs.pre_norm_score, gs.pre_norm_level)
    hist = ok(client.get(f'/api/pools/{b["cycle_id"]}/records', headers=h))
    assert [x['event'] for x in hist] == ['publish_pool', 'choose_level'] and KEEP in hist[1]['note']


@pytest.mark.br('BR-24.2', 'BR-44.4', 'BR-23.2')
@pytest.mark.req('DR-25')
def test_late_entry_gets_no_change_of_her_own_and_the_others_keep_the_campus_level(client, db):
    """C04: +15% on 12/12; EMP-059 enters on 13/12 (Pre-Normalized, the campus level never covers her by itself). The box
    names the campus level (C1); publish with the reason → a record of her own No Change, the 5 others keep +15%."""
    late(db, dt.date(2026, 12, 12))
    h = login(client, CHR_004)
    ok(apply_pool(client, h, 'C04', 'NL-P15'))
    go(db, dt.date(2026, 12, 13))
    assert steps.rate_l1(db, sheet(db, 'EMP-059')) is True
    db.expire_all()
    b = board(client, h, 'C04')
    info = b['publish_info']
    assert (info['people'], info['normalized'], info['pending']) == (6, 5, 1)
    assert info['pool_level'] == {'level_code': 'NL-P15', 'name': 'Scale Up 15%', 'pct': '0.1500'}
    out = ok(publish(client, h, 'C04', KEEP))
    assert out['cycle_status'] == 'Published'
    by = {(r.scope_type, r.pool_or_emp): r for r in _records(db, b['cycle_id'])}
    assert (by[('Employee', 'EMP-059')].level_code, by[('Employee', 'EMP-059')].reason) == ('NL-000', KEEP)
    assert by[('Pool', 'C04')].level_code == 'NL-P15' and len(by) == 2
    late_one, other = sheet(db, 'EMP-059'), sheet(db, 'EMP-056')
    assert (late_one.status, late_one.final_score, D(late_one.norm_pct)) == ('Published', late_one.pre_norm_score, D(0))
    assert (other.status, D(other.norm_pct)) == ('Published', D('0.15'))
    assert member(out, 'EMP-056')['own_pct'] is None and D(member(out, 'EMP-059')['own_pct']) == D(0)


@pytest.mark.br('BR-44.5')
@pytest.mark.req('PM-34')
def test_waiting_for_the_l1_still_blocks_and_the_box_only_tells_why(client, db):
    """C04 on 12/12: EMP-059 still waits for her L1 (latest date 15/12/2026 of POL-2026). The button opens the box
    (open_publish) but publish is not allowed; the box gets the count and the date, never the code; a reason changes nothing."""
    late(db, dt.date(2026, 12, 12))
    h = login(client, CHR_004)
    b = board(client, h, 'C04')
    info = b['publish_info']
    assert 'open_publish' in b['allowed_actions'] and 'publish' not in b['allowed_actions']
    assert (info['waiting'], info['l1_last_date'], info['block']['code']) == (1, '2026-12-15', 'BR-44.5')
    assert 'EMP-059' not in str(info)
    r = publish(client, h, 'C04', KEEP)
    assert r.status_code == 409 and r.json()['code'] == 'BR-44.5'
    assert _records(db, b['cycle_id']) == []


@pytest.mark.br('BR-24.1', 'BR-27.1')
def test_messages_say_campus_and_people_by_the_guideline_are_whole(client, db):
    """B8: what menu 4 tells the user says "campus"; B4: people by the guideline = standard share × people, half-up."""
    late(db)
    h = login(client, CHR_004)
    b = board(client, h, 'C01')
    assert [r['expected_people'] for r in b['distribution']] == [int((D(r['expected'])).quantize(D(1), 'ROUND_HALF_UP'))
                                                                  for r in b['distribution']]
    whole = {r['level_code']: r['expected_people'] for r in b['distribution']}
    assert (whole['2A'], whole['1B'], whole['1A']) == (2, 1, 0)                 # 8% × 19 = 1.52 → 2, 0.95 → 1, 2% × 19 = 0.38 → 0
    ok(apply_pool(client, h, 'C01', 'NL-M15'))
    ok(publish(client, h, 'C01'))
    again = apply_pool(client, h, 'C01', 'NL-M10')
    assert again.status_code == 409 and again.json()['message'] == 'Campus C01 đã publish: không chuẩn hóa lại được'
    stale = client.post(f'/api/pools/{board(client, h, "C02")["cycle_id"]}/publish', json={'revision': 99}, headers=h)
    assert stale.status_code == 409 and stale.json()['message'].startswith('Campus C02 vừa được Corporate HR khác chuẩn hóa')
