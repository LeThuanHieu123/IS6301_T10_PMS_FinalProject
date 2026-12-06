"""INC-7b late L1 rating, lock at the latest date, reminders, backup and a new L1 at Year-End, the Demo tools generator and the
data of 2025 / 2026 (brief INC-07 "INC-7b" AC-b8, AC-b9, AC-b11; TS-32.1, TS-33.2, TS-33.3; BR-44, BR-45, BR-29.3, BR-32.7)."""
import datetime as dt
from decimal import Decimal

import pytest
from inc7b_helpers import (
    CHR_007,
    L1_036,
    block,
    fill_summary,
    go,
    hrms,
    kpis,
    l1_rows,
    login,
    put_l1,
    rate_l1,
    sheet,
    steps,
    talk,
    told,
    user,
    year_end_2026,
)
from sqlalchemy import func, select

from app.core.roles import campus_hr_codes
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Employee
from app.data.system_tables import AuditLog
from app.scenarios.inc7b_yearend import ye_l1_2026, ye_late_2026
from app.services.access.hr_people import corporate_hr_for_campus
from app.services.rating import score
from app.services.yearend import scoring


@pytest.mark.ts('TS-32.1')
@pytest.mark.br('BR-44.1', 'BR-44.2', 'BR-44.3', 'BR-32.7')
@pytest.mark.req('PM-26', 'TR-goal_sheet.date_l1_max_passed>ye_manager_missing')
def test_ts32_1_late_l1_reminders_then_the_lock(client, db):
    year_end_2026(db, dt.date(2026, 11, 26))
    oanh = login(client, user(db, 'EMP-056'))
    go(db, dt.date(2026, 11, 27))
    assert any(n.recipient_emp == 'EMP-056' for n in told(db, 'YE_L1_REMINDER'))                         # −3 before 30/11
    steps.rate_l1(db, sheet(db, 'EMP-021'))                                                               # a Submit before 01/12
    assert told(db, 'NORMALIZATION_START') == []                                                          # … tells nobody (BR-32.7)
    go(db, dt.date(2026, 11, 30))
    assert sum(n.recipient_emp == 'EMP-056' for n in told(db, 'YE_L1_REMINDER')) == 2                    # day 0
    go(db, dt.date(2026, 12, 1))
    late = {n.recipient_emp for n in told(db, 'YE_L1_LATE_REMINDER')}
    assert 'EMP-056' in late and {'EMP-060', 'EMP-078', 'EMP-020'} <= late                                         # L1s + Campus HR C04
    c04 = [g for g in db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026', GoalSheet.calibration_pool == 'C04',
                                                           GoalSheet.status.in_(('YE Self-Rated', 'YE Self-Missing'))))]
    mine = [g for g in c04 if g.emp_code not in campus_hr_codes(db)]
    assert len(mine) < len(c04)                                                                           # C04 has goal sheets of Campus HR
    to_hr = next(n for n in told(db, 'YE_L1_LATE_REMINDER') if n.recipient_emp == 'EMP-060')
    assert f'còn {len(mine)} nhân viên' in to_hr.body                                                         # BR-36.9: theirs not counted
    assert db.scalar(select(func.count()).select_from(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026',
                                                                       GoalSheet.status == 'Pre-Normalized')) == 1   # nobody rated in her place
    go(db, dt.date(2026, 12, 2))
    for e in ('EMP-022', 'EMP-023'):                                                                     # EMP-020 has nobody left …
        steps.rate_l1(db, sheet(db, e))
    go(db, dt.date(2026, 12, 7))
    assert sum(n.recipient_emp == 'EMP-056' for n in told(db, 'YE_L1_LATE_REMINDER')) == 2               # +7
    assert not any(n.recipient_emp == 'EMP-020' and n.biz_date == dt.date(2026, 12, 7)
                   for n in told(db, 'YE_L1_LATE_REMINDER'))                                               # … so no reminder
    go(db, dt.date(2026, 12, 10))
    before = len(told(db, 'NORMALIZATION_START'))
    for gs_id in ('GS-2026-057', 'GS-2026-058'):
        b = block(client, oanh, gs_id)
        assert b['cycle_status'] == 'Normalization' and 'save_l1' in b['allowed_actions']                # tab still open after 01/12
        b = fill_summary(client, oanh, gs_id, 'L1')                                                         # BR-47.5
        assert put_l1(client, oanh, gs_id, l1_rows(client, oanh, b), b['revision'], submit=True).status_code == 200
    new = told(db, 'NORMALIZATION_START')[before:]
    assert new and {n.recipient_emp for n in new} == set(corporate_hr_for_campus(db, 'C04'))             # new people in the pool
    go(db, dt.date(2026, 12, 14))
    assert sum(n.recipient_emp == 'EMP-056' for n in told(db, 'YE_L1_LATE_REMINDER')) == 3               # +14
    go(db, dt.date(2026, 12, 15))
    assert 'save_l1' in block(client, oanh, 'GS-2026-059')['allowed_actions']                           # last day still open
    go(db, dt.date(2026, 12, 16))
    gs = sheet(db, 'EMP-059')
    assert (gs.status, gs.l1_missing, gs.pre_norm_score) == ('YE Manager-Missing', 'Y', None)
    b = block(client, oanh, 'GS-2026-059')
    assert 'save_l1' not in b['allowed_actions'] and b['ye']['l1_missing'] and 'hạn đánh giá tối đa' in b['blocked']['save_l1']
    rev = gs.revision
    go(db, dt.date(2026, 12, 20))
    assert sheet(db, 'EMP-059').revision == rev                                                          # a second run changes nothing


@pytest.mark.ts('TS-33.2')
@pytest.mark.br('BR-45.3', 'BR-45.6', 'BR-29.3')
@pytest.mark.req('PM-27@INC-7')
def test_ts33_2_backup_goes_on_with_the_draft_then_the_new_coordinator(client, db):
    year_end_2026(db, dt.date(2026, 11, 3))
    huy = login(client, user(db, 'EMP-037'))
    b = block(client, huy, 'GS-2026-039')
    draft = l1_rows(client, huy, b, picks={'ACA-01': ('3B', 'Bản dở của thầy Huy')})
    assert put_l1(client, huy, 'GS-2026-039', draft, b['revision']).status_code == 200
    assert talk(client, huy, 'GS-2026-039', 'Thầy Huy hỏi HR về ACA-01').status_code == 200
    go(db, dt.date(2026, 11, 5))
    hr = login(client, CHR_007)
    hrms(client, hr, 'emp037-leaves')
    toan = login(client, L1_036)
    team = client.get('/api/team-review', headers=toan).json()
    assert {(r['emp_code'], r['acting_for']) for r in team['rows']} >= {(e, 'Hoàng Gia Huy') for e in ('EMP-038', 'EMP-039', 'EMP-040')}
    d = block(client, toan, 'GS-2026-039')
    assert kpis(d)['ACA-01']['l1']['note'] == 'Bản dở của thầy Huy' and d['talk'][0]['author'] == 'Hoàng Gia Huy'
    rate_l1(client, toan, 'GS-2026-039', rows=l1_rows(client, toan, d, picks={'ACA-01': ('3B', 'Bản dở của thầy Huy')}))
    rate_l1(client, toan, 'GS-2026-038')
    assert (sheet(db, 'EMP-039').ye_l1_submitted_by, sheet(db, 'EMP-038').ye_l1_submitted_by) == ('EMP-036', 'EMP-036')
    a = db.scalar(select(AuditLog).where(AuditLog.entity_key == 'GS-2026-039', AuditLog.event == 'submit_ye_l1'))
    assert (a.actor_emp, a.on_behalf_of) == ('EMP-036', 'EMP-037')
    go(db, dt.date(2026, 11, 10))
    hrms(client, hr, 'new-coordinator-c02')
    assert client.post('/api/accounts', json={'emp_code': 'EMP-073', 'manual_roles': [], 'campuses': []}, headers=hr).status_code == 200
    assert client.get('/api/goal-sheets/GS-2026-040/year-end', headers=toan).status_code == 403          # backup stops
    new = login(client, user(db, 'EMP-073'))
    rows = {r['emp_code'] for r in client.get('/api/team-review', headers=new).json()['rows']}
    assert {'EMP-038', 'EMP-039', 'EMP-040'} <= rows
    rate_l1(client, new, 'GS-2026-040')
    assert sheet(db, 'EMP-040').ye_l1_submitted_by == 'EMP-073'
    kept = block(client, new, 'GS-2026-039')
    assert kept['l1_side']['submitted_by'] == 'Phạm Văn Toàn' and kept['talk'][0]['author'] == 'Hoàng Gia Huy'


@pytest.mark.ts('TS-33.3')
@pytest.mark.req('PM-27@INC-7')
def test_ts33_3_no_usable_backup_means_nobody_rates(client, db):
    year_end_2026(db, dt.date(2026, 11, 3))
    hr = login(client, CHR_007)
    hrms(client, hr, 'emp002-leaves')
    r = client.post('/api/demo/hrms/employee-change', json={'emp_code': 'EMP-036', 'status': 'Inactive'}, headers=hr)
    assert r.status_code == 200, r.text
    assert db.get(Employee, 'EMP-036').backup_resource == 'EMP-002'
    for e in ('EMP-037', 'EMP-041', 'EMP-076'):
        b = block(client, login(client, user(db, 'EMP-004')), f'GS-2026-{e[-3:]}')
        assert b['rater'] is None, e
    assert steps.rate_l1(db, sheet(db, 'EMP-037')) is False


def test_generator_hits_the_calibration_pool_and_the_scenarios(client, db):
    """CR-001 row 4 (decision 0009 B1): S-YE2026L1 then the Demo tools button: every person of sheet Calibration_Pool who
    self-rated gets exactly his score; people locked at 5B get the closest one."""
    ye_l1_2026(db)
    go(db, dt.date(2026, 11, 5))
    assert sheet(db, 'EMP-022').status == 'YE Self-Rated' and sheet(db, 'EMP-027').status == 'YE Self-Missing'
    out = client.post('/api/demo/year-end/generate', headers=login(client, CHR_007))
    assert out.status_code == 200, out.text
    assert out.json()['l1'] >= 40
    goals = steps.targets()
    for gs in db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026', GoalSheet.emp_code.in_(goals))):
        if gs.self_missing == 'Y' or gs.emp_code == 'EMP-022':
            continue
        assert (gs.status, gs.pre_norm_score) == ('Pre-Normalized', goals[gs.emp_code]), gs.emp_code
        assert gs.pre_norm_level == score.level_of(goals[gs.emp_code])
    assert sheet(db, 'EMP-022').pre_norm_score == Decimal('7.758')
    assert scoring.result(db, sheet(db, 'EMP-027'))['total'] == Decimal('7.3')                         # 5B self caps it


def test_s_yelate2026_and_seed_2025(db):
    ye_late_2026(db)
    go(db, dt.date(2026, 12, 16))
    db.expire_all()
    assert sheet(db, 'EMP-059').status == 'YE Manager-Missing'
    assert {sheet(db, e).status for e in ('EMP-057', 'EMP-058', 'EMP-022', 'EMP-075')} == {'Pre-Normalized'}
    assert (sheet(db, 'EMP-022').pre_norm_score, sheet(db, 'EMP-075').pre_norm_score) == (Decimal('7.758'), Decimal('8.1'))
    s25 = list(db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2025')))
    assert len(s25) == 43 and {g.status for g in s25} == {'Published'}                     # seed L6 (INC-8) published 2025
    g = s25[0]
    assert g.pre_norm_score == scoring.result(db, g)['total'] and scoring.weights(db, g) == (Decimal(20), Decimal(80))
