"""CR-034 (decision 0036 B1, B3, B4, B8, B9, B12, C1, C2): the warning of a level follows Final (Post Norm) and goes quiet
once the campus is published; publish keeps the settings in force for the cycle of the campus (BR-27.3), its board and tab
Cài đặt read them from then on, read only; saving the settings while viewing a published cycle is refused; the preview
gives the levels off the guideline now and with the level tried; what the user reads says "nhân viên"."""
import datetime as dt
from decimal import Decimal

import pytest
from inc8_helpers import CHR_004, apply_pool, board, cid, late, login, ok, publish
from sqlalchemy import select

from app.data.config_tables import AppraisalCycle
from app.data.norm_tables import NormalizationSettingSnapshot
from app.data.system_tables import AuditLog

D = Decimal
KEEP = 'Điểm campus sát bell curve chuẩn, giữ nguyên'


def _settings(client, h, cycle_id: int | None = None) -> dict:
    return ok(client.get('/api/normalization/settings', params={'cycle_id': cycle_id} if cycle_id else None, headers=h))


def _moved(s: dict) -> list[dict]:
    """The guideline of `s` with 1% moved from 3A to 3B (still 100%)."""
    out = [{'level_code': g['level_code'], 'standard_share': float(g['standard_share']), 'tolerance': float(g['tolerance'])}
           for g in s['guideline']]
    for g in out:
        g['standard_share'] = round(g['standard_share'] + {'3A': -0.01, '3B': 0.01}.get(g['level_code'], 0), 4)
    return out


def _share(b: dict, level: str) -> str:
    return next(r['standard_share'] for r in b['distribution'] if r['level_code'] == level)


@pytest.mark.br('BR-27.1', 'BR-28.1')
def test_the_warning_follows_final_and_the_preview_counts_levels_off_before_and_after(client, db):
    """C01 on 16/12 (19 people, no level yet): Final = Actual, so `alert` = the warning of Actual. Preview −15%: the levels
    off now and with the level tried (B12): 2A 2B 3A 3B 4A → 2A 3A 3B 4B. After applying it the alert follows Final, not
    Actual (B1, C1): 2B (Actual 9, Final 3, Ideal 2) is no longer off, 4B (Actual 1, Final 0) is now off, 3A takes 9."""
    late(db)
    h = login(client, CHR_004)
    b = board(client, h, 'C01')
    rows = b['distribution']
    assert all(r['alert'] == r['post_warn'] == r['warn'] for r in rows)
    before = [r['level_code'] for r in rows if r['post_warn']]
    p = ok(client.post(f"/api/pools/{b['cycle_id']}/preview", json={'level_code': 'NL-M15'}, headers=h))
    assert p['people'] == 19 and p['off_before'] == before
    assert p['off_after'] == [r['level_code'] for r in p['distribution'] if r['post_warn']]
    after = ok(apply_pool(client, h, 'C01', 'NL-M15'))
    by = {r['level_code']: r for r in after['distribution']}
    assert [k for k, r in by.items() if r['alert']] == p['off_after']
    assert (before, p['off_after']) == (['2A', '2B', '3A', '3B', '4A'], ['2A', '3A', '3B', '4B'])
    assert (by['2B']['count'], by['2B']['post_count'], by['2B']['warn'], by['2B']['alert']) == (9, 3, True, False)
    assert (by['4B']['warn'], by['4B']['alert'], D(by['4B']['post_deviation'])) == (False, True, D('-0.08'))
    assert (by['3A']['post_count'], by['3A']['alert']) == (9, True)


@pytest.mark.br('BR-27.3', 'BR-27.1')
@pytest.mark.req('PM-36', 'PM-34')
def test_publish_keeps_the_settings_and_a_later_edit_never_moves_the_published_board(client, db):
    """Publish C01 → its snapshot holds the settings in force (default: 3A 23% ± 5%, minimum 5, by EMP-004 on 16/12/2026).
    Then 1% moves from 3A to 3B, saved while viewing C02 (not published): C02 reads 22%, C01 still 23%. After publish no
    level of C01 is coloured (B3) though its deviations stay."""
    late(db)
    h = login(client, CHR_004)
    ok(apply_pool(client, h, 'C01', 'NL-M15'))
    out = ok(publish(client, h, 'C01'))
    c01 = out['cycle_id']
    snap = db.get(NormalizationSettingSnapshot, c01)
    assert (snap.min_pool_size, snap.saved_by, snap.saved_at.date()) == (5, 'EMP-004', dt.date(2026, 12, 16))
    assert {g['level_code']: g['standard_share'] for g in snap.guideline}['3A'] == '0.2300'
    assert not any(r['alert'] for r in out['distribution']) and any(r['post_warn'] for r in out['distribution'])
    now = _settings(client, h, cid(client, h, 'C02'))
    assert now['snapshot_at'] is None and 'save_settings' in now['allowed_actions']
    ok(client.put('/api/normalization/settings', json={'guideline': _moved(now), 'min_pool_size': 4,
                                                       'cycle_id': cid(client, h, 'C02')}, headers=h))
    assert (_share(board(client, h, 'C02'), '3A'), _share(board(client, h, 'C01'), '3A')) == ('0.220000', '0.230000')
    assert board(client, h, 'C01')['min_pool_size'] == 5 and board(client, h, 'C02')['min_pool_size'] == 4
    kept = _settings(client, h, c01)
    assert kept['snapshot_at'].startswith('2026-12-16') and kept['updated_by'] == 'Phạm Đức Long'
    assert 'save_settings' not in kept['allowed_actions'] and kept['min_pool_size'] == 5
    assert {g['level_code']: g['standard_share'] for g in kept['guideline']}['3A'] == '0.2300'
    assert {g['level_code']: g['standard_share'] for g in _settings(client, h)['guideline']}['3A'] == '0.2200'


@pytest.mark.br('BR-27.3')
@pytest.mark.req('PM-36')
def test_saving_the_settings_while_viewing_a_published_cycle_is_refused(client, db):
    """The cycles of 2025 were published by the seed with the default settings (C2): the tab of C01 2025 is read only
    (snapshot of 12/12/2025) and a save sent from it is refused with BR-27.3, nothing changed."""
    late(db)
    h = login(client, CHR_004)
    old = db.scalar(select(AppraisalCycle).where(AppraisalCycle.appraisal_year == 2025, AppraisalCycle.org_code == 'C01'))
    kept = _settings(client, h, old.id)
    assert kept['snapshot_at'].startswith('2025-12-12') and 'save_settings' not in kept['allowed_actions']
    r = client.put('/api/normalization/settings', json={'guideline': _moved(kept), 'min_pool_size': 5, 'cycle_id': old.id},
                   headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-27.3', r.text
    assert 'chỉ xem' in r.json()['message']
    assert {g['level_code']: g['standard_share'] for g in _settings(client, h)['guideline']}['3A'] == '0.2300'


@pytest.mark.br('BR-27.1', 'BR-44.5', 'BR-25.2')
def test_messages_say_nhan_vien_and_muc_lech_cho_phep(client, db):
    """B8, B9: the block of publish, the history of publish and the checks of the settings say "nhân viên" and "mức lệch
    cho phép", never "người" or "dung sai"."""
    late(db, dt.date(2026, 12, 12))
    h = login(client, CHR_004)
    assert board(client, h, 'C04')['publish_info']['block']['message'].startswith('Còn 1 nhân viên chờ L1 đánh giá')
    s = _settings(client, h)
    bad = _moved(s)
    bad[0]['tolerance'] = -0.01
    r = client.put('/api/normalization/settings', json={'guideline': bad, 'min_pool_size': 0}, headers=h)
    f = r.json()['fields']
    assert r.status_code == 409 and f['1A.tolerance'] == 'Mức lệch cho phép từ 0% tới 100%'
    assert f['min_pool_size'] == 'Số nhân viên tối thiểu là số nguyên từ 1'
    ok(publish(client, h, 'C01', KEEP))
    row = db.scalar(select(AuditLog).where(AuditLog.entity == 'Appraisal Cycle', AuditLog.event == 'publish_pool',
                                           AuditLog.entity_key.like('% C01')).order_by(AuditLog.id.desc()).limit(1))
    assert row.reason == 'Publish campus C01: 19 nhân viên'                       # history of the cycle (menu 8.2)
