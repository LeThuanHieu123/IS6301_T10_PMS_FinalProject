"""INC-8 board and Settings through the API (brief INC-08 "INC-8" AC-n2, AC-n4, AC-n8; review G4.8 lượt 0 F4: the parts the
oracle markers claimed need their own API test): category only filters, warnings on the pool being viewed with the number
of people and no block on publish, rounded rating with the decimal next to it, the 5B flag, only Corporate HR publishes,
the Settings (guideline, minimum people of a pool)."""
from decimal import Decimal

import pytest
from inc8_helpers import (
    CAHR_C01,
    CHR_004,
    GS_022,
    L1_020,
    apply_pool,
    board,
    cid,
    late,
    login,
    member,
    ok,
    publish,
    user,
)

D = Decimal


@pytest.mark.br('BR-25.1')
@pytest.mark.ts('TS-13.1')
def test_academic_and_non_academic_share_the_pool_category_only_filters(client, db):
    late(db)
    h = login(client, CHR_004)
    b = board(client, h, 'C01')
    assert {m['category'] for m in b['members']} == {'Academic', 'Non-Academic'}
    filtered = ok(client.get(f'/api/pools/{b["cycle_id"]}/board', params={'category': 'Academic'}, headers=h))
    assert (filtered['people'], filtered['pool_mean'], filtered['suggested_pct']) == (19, b['pool_mean'], b['suggested_pct'])
    assert len(filtered['members']) == 19                     # the filter is on the screen (people table), never on the pool


@pytest.mark.br('BR-27.1')
@pytest.mark.ts('TS-13.1')
def test_warning_counts_people_of_the_viewed_pool_and_never_blocks(client, db):
    """C02 (6 people): one person = 16.7%, so some level is always off the guideline before and after; still published."""
    late(db)
    h = login(client, CHR_004)
    b = board(client, h, 'C02')
    by = {r['level_code']: r for r in b['distribution']}
    assert sum(r['count'] for r in b['distribution']) == 6
    assert any(r['warn'] for r in b['distribution'])
    two_b = by['2B']                                          # EMP-039 7.1 → 2B: 1 of 6
    assert (two_b['count'], D(two_b['share']), D(two_b['expected'])) == (1, D('0.166667'), D('0.72'))
    assert two_b['expected_people'] == 1                      # CR-033 B4: shown as a whole person, 0.72 → 1 (half-up)
    assert D(two_b['deviation']) == D('0.166667') - D('0.12')
    b = ok(apply_pool(client, h, 'C02', 'NL-000', 'Pool gần bell curve chuẩn'))
    assert any(r['post_warn'] for r in b['distribution']) and b['publish_info']['block'] is None and 'publish' in b['allowed_actions']
    assert ok(publish(client, h, 'C02'))['cycle_status'] == 'Published'


@pytest.mark.br('BR-28.1')
@pytest.mark.req('DR-13', 'PM-32')
def test_board_shows_the_rounded_rating_with_the_decimal_and_the_5b_flag(client, db):
    late(db)
    h = login(client, CHR_004)
    b = board(client, h, 'C01')
    m = member(b, 'EMP-022')
    assert (m['pre_norm_score'], m['pre_norm_level'], m['self_missing']) == ('7.758000', '2A', False)
    assert member(b, 'EMP-027')['self_missing'] is True and member(b, 'EMP-074')['self_missing'] is True   # DR-13
    p = ok(client.post(f'/api/pools/{b["cycle_id"]}/preview', json={'people': {'EMP-022': 'NL-P05'}}, headers=h))
    assert (member(p, 'EMP-022')['post_score'], member(p, 'EMP-022')['post_level']) == ('8.145900', '2A')
    assert member(p, 'EMP-021')['post_score'] is None and p['changed_count'] == 0


@pytest.mark.br('BR-24.1')
@pytest.mark.req('PM-34')
def test_only_corporate_hr_publishes(client, db):
    late(db)
    h = login(client, CHR_004)
    ok(apply_pool(client, h, 'C01', 'NL-M15'))
    c01 = cid(client, h, 'C01')
    for who in (CAHR_C01, L1_020):
        assert client.post(f'/api/pools/{c01}/publish', headers=login(client, who)).status_code == 403
    assert ok(publish(client, h, 'C01'))['cycle_status'] == 'Published'
    again = apply_pool(client, h, 'C01', 'NL-M10')
    assert again.status_code == 409 and 'BR-24.1' in again.text            # read-only after publish
    assert client.post(f'/api/goal-sheets/{GS_022}/norm-level', json={'level_code': 'NL-000', 'reason': 'x'},
                       headers=h).status_code == 409


@pytest.mark.req('PM-33', 'PM-34')
def test_stale_board_revision_is_refused(client, db):
    """Review G4.8 lượt 1 F1: two Corporate HR on C01; A reads the board (revision r), B applies −5%; A applies or publishes with
    r → 409 DR-05 "tải lại board", nothing changed; with the new revision it goes through."""
    late(db)
    a, b = login(client, CHR_004), login(client, user(db, 'EMP-005'))
    seen = board(client, a, 'C01')['revision']
    c01 = cid(client, a, 'C01')
    ok(client.post(f'/api/pools/{c01}/level', json={'level_code': 'NL-M05', 'reason': 'B áp trước', 'revision': seen}, headers=b))
    for r in (client.post(f'/api/pools/{c01}/level', json={'level_code': 'NL-M15', 'reason': 'A áp sau', 'revision': seen}, headers=a),
              client.post(f'/api/goal-sheets/{GS_022}/norm-level', json={'level_code': 'NL-000', 'reason': 'x', 'revision': seen}, headers=a),
              client.post(f'/api/pools/{c01}/publish', json={'revision': seen}, headers=a)):
        assert r.status_code == 409 and r.json()['code'] == 'DR-05'
    now = board(client, a, 'C01')
    assert now['pool_level']['level_code'] == 'NL-M05' and now['revision'] != seen and now['cycle_status'] == 'Normalization'
    assert ok(client.post(f'/api/pools/{c01}/publish', json={'revision': now['revision']}, headers=a))['cycle_status'] == 'Published'


def _settings(client, h) -> dict:
    return ok(client.get('/api/normalization/settings', headers=h))


@pytest.mark.br('BR-25.2', 'BR-27.1')
@pytest.mark.req('PM-36')
def test_settings_guideline_and_minimum_people(client, db):
    """C04 has 5 people: with the minimum 5 it has a suggestion (+15%), with 6 none; a guideline not adding up to 100% or with
    a negative tolerance is refused; the ideal mean follows the guideline; a level already applied does not move."""
    late(db)
    h = login(client, CHR_004)
    s = _settings(client, h)
    assert (s['min_pool_size'], D(s['ideal_mean']), len(s['guideline']), len(s['levels'])) == (5, D('5.5'), 10, 7)
    assert [x['level_code'] for x in s['levels']] == ['NL-M15', 'NL-M10', 'NL-M05', 'NL-000', 'NL-P05', 'NL-P10', 'NL-P15']
    ok(apply_pool(client, h, 'C01', 'NL-M15'))
    rows = [{'level_code': g['level_code'], 'standard_share': float(g['standard_share']), 'tolerance': float(g['tolerance'])}
            for g in s['guideline']]
    bad = [dict(r, standard_share=0.5) if r['level_code'] == '1A' else r for r in rows]
    r = client.put('/api/normalization/settings', json={'guideline': bad, 'min_pool_size': 5}, headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-27.1' and 'total' in r.json()['fields']
    neg = [dict(r, tolerance=-0.01) if r['level_code'] == '3A' else r for r in rows]
    r = client.put('/api/normalization/settings', json={'guideline': neg, 'min_pool_size': 5}, headers=h)
    assert r.status_code == 409 and '3A.tolerance' in r.json()['fields']
    assert client.put('/api/normalization/settings', json={'guideline': rows, 'min_pool_size': 0}, headers=h).status_code == 409
    fine = [dict(r, standard_share=0.12345) if r['level_code'] == '2B' else dict(r, standard_share=0.22655) if r['level_code'] == '3A' else r
            for r in rows]                                    # adds up to 100% but 12.345% has 3 decimals (review G4.8 lượt 1 F4)
    r = client.put('/api/normalization/settings', json={'guideline': fine, 'min_pool_size': 5}, headers=h)
    assert r.status_code == 409 and '2B.standard_share' in r.json()['fields']
    moved = [dict(r, standard_share=r['standard_share'] + (0.02 if r['level_code'] == '1A' else -0.02 if r['level_code'] == '5B' else 0))
             for r in rows]                                   # 1A 4%, 5B 0%: ideal 5.5 + 0.02 × 10 − 0.02 × 1 = 5.68
    out = ok(client.put('/api/normalization/settings', json={'guideline': moved, 'min_pool_size': 6}, headers=h))
    assert (out['min_pool_size'], D(out['ideal_mean'])) == (6, D('5.68'))
    assert out['updated_by'] is not None
    assert board(client, h, 'C04')['suggested_pct'] is None                # 5 < 6 (BR-25.2)
    c01 = board(client, h, 'C01')
    assert D(c01['ideal_mean']) == D('5.68') and c01['pool_level']['level_code'] == 'NL-M15'
    assert member(c01, 'EMP-022')['post_score'] == '6.594300'
    assert client.get('/api/normalization/settings', headers=login(client, CAHR_C01)).status_code == 403
