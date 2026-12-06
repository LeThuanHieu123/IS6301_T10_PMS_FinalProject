"""INC-8 publish, Đóng chu kỳ and the seed of 2025 (brief INC-08 "INC-8" AC-n6, AC-n9, AC-n10; BR-24.1, BR-44.5, BR-37.4,
BR-29.2, BR-39.9, DR-23, DR-31; PM-34, PM-41; TR publish_pool ×3, TR close_cycle)."""
import datetime as dt
from decimal import Decimal

import pytest
from inc8_helpers import (
    CAHR_C01,
    CHR_004,
    CHR_007,
    GS_022,
    L1_020,
    apply_pool,
    board,
    cid,
    late,
    login,
    ok,
    publish,
    sheet,
    told,
)
from sqlalchemy import select

from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.norm_tables import NormalizationRecord
from app.data.org_tables import Employee

D = Decimal


@pytest.mark.br('BR-24.1', 'BR-44.5', 'BR-37.4')
@pytest.mark.req('PM-34', 'DR-23', 'TR-appraisal_cycle.publish_pool>published', 'TR-goal_sheet.publish_pool>published',
                 'TR-normalization_record.publish_pool>confirmed')
def test_publish_moves_goal_sheets_records_and_cycle(client, db):
    late(db)
    h = login(client, CHR_004)
    ok(apply_pool(client, h, 'C01', 'NL-M15'))
    ok(client.post(f'/api/goal-sheets/{GS_022}/norm-level', json={'level_code': 'NL-000', 'reason': 'Giữ điểm'}, headers=h))
    b = ok(publish(client, h, 'C01'))
    assert b['cycle_status'] == 'Published' and b['allowed_actions'] == [] and b['pool_level']['status'] == 'Confirmed'
    assert {m['status'] for m in b['members']} == {'Published'}
    gs = sheet(db, 'EMP-022')
    assert (gs.status, gs.published_date, gs.final_level, D(gs.norm_pct)) == ('Published', dt.date(2026, 12, 16), '2A', D(0))
    recs = db.scalars(select(NormalizationRecord).where(NormalizationRecord.cycle_id == b['cycle_id'])).all()
    assert {r.status for r in recs} == {'Confirmed'} and len(recs) == 2
    hist = ok(client.get(f'/api/pools/{b["cycle_id"]}/records', headers=h))
    assert hist[0]['status'] == 'Confirmed' and {x['event'] for x in hist} == {'choose_level', 'publish_pool'}
    assert {n.recipient_emp for n in told(db, 'RESULT_PUBLISHED')} >= {'EMP-022', 'EMP-027'}
    talk = client.post(f'/api/goal-sheets/{GS_022}/year-end/talk', json={'content': 'Hỏi thêm'}, headers=login(client, L1_020))
    assert talk.status_code == 409 and 'BR-37.2' in talk.text                       # BR-37.4: publish closes the talk
    assert board(client, h, 'C02')['cycle_status'] == 'Normalization'               # one pool = one campus


@pytest.mark.req('DR-31')
@pytest.mark.br('BR-37.4')
def test_published_goal_sheet_keeps_the_l1_of_the_publish_day(client, db):
    """BR-29.2, DR-31: after publish HRMS moves EMP-022 under EMP-024; GS-2026-022 still names EMP-020."""
    late(db)
    h = login(client, CHR_004)
    ok(apply_pool(client, h, 'C01', 'NL-M15'))
    ok(publish(client, h, 'C01'))
    r = client.post('/api/demo/hrms/employee-change', json={'emp_code': 'EMP-022', 'reports_to': 'EMP-024'},
                    headers=login(client, CHR_007))
    assert r.status_code == 200, r.text
    db.expire_all()
    assert db.get(Employee, 'EMP-022').reports_to == 'EMP-024' and sheet(db, 'EMP-022').l1_emp_code == 'EMP-020'


@pytest.mark.br('BR-44.6')
def test_result_published_goes_to_the_pool_and_the_active_l1_missing_only(client, db):
    """C04 on 16/12: the 5 people of the pool and EMP-059 (YE Manager-Missing, reads "Chưa có kết quả") are told; after
    EMP-059 leaves (Inactive, account locked) she is not (review G4.8 lượt 1 F3)."""
    late(db)
    h = login(client, CHR_004)
    ok(apply_pool(client, h, 'C04', 'NL-P15'))
    ok(publish(client, h, 'C04'))
    assert {n.recipient_emp for n in told(db, 'RESULT_PUBLISHED')} == {'EMP-056', 'EMP-057', 'EMP-058', 'EMP-060', 'EMP-078', 'EMP-059'}
    db.get(Employee, 'EMP-065').status = 'Inactive'                  # C05: a member who left is not told either (BR-13.5)
    db.get(Employee, 'EMP-068').status = 'Inactive'
    before = {n.id for n in told(db, 'RESULT_PUBLISHED')}
    ok(apply_pool(client, h, 'C05', 'NL-P05'))
    ok(publish(client, h, 'C05'))
    new = {n.recipient_emp for n in told(db, 'RESULT_PUBLISHED') if n.id not in before}
    assert new == {'EMP-066', 'EMP-067', 'EMP-069', 'EMP-079'}


@pytest.mark.br('BR-44.6')
def test_l1_missing_who_left_is_not_told(client, db):
    late(db)
    db.get(Employee, 'EMP-059').status = 'Inactive'
    db.flush()
    h = login(client, CHR_004)
    ok(apply_pool(client, h, 'C04', 'NL-P15'))
    ok(publish(client, h, 'C04'))
    assert 'EMP-059' not in {n.recipient_emp for n in told(db, 'RESULT_PUBLISHED')}


def test_a_pool_with_nobody_in_it_can_be_published(client, db):
    """Review G4.8 lượt 0 F8: every person of C02 left before publish: the pool has nobody, publish still closes the stage."""
    late(db)
    for gs in db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026', GoalSheet.calibration_pool == 'C02')):
        db.get(Employee, gs.emp_code).status = 'Inactive'
    db.flush()
    h = login(client, CHR_004)
    b = board(client, h, 'C02')
    assert b['people'] == 0 and b['suggested_pct'] is None and b['publish_info']['block'] is None
    assert ok(publish(client, h, 'C02'))['cycle_status'] == 'Published'


@pytest.mark.br('BR-39.9')
@pytest.mark.req('PM-41', 'TR-appraisal_cycle.close_cycle>closed')
def test_close_cycle_only_after_publish_and_only_corporate_hr(client, db):
    late(db)
    h, cahr = login(client, CHR_004), login(client, CAHR_C01)
    c01 = cid(client, h, 'C01')
    detail = ok(client.get(f'/api/cycles/{c01}', headers=h))
    assert 'close' not in detail['allowed_actions']
    assert client.post(f'/api/cycles/{c01}/close', headers=h).status_code == 409
    ok(apply_pool(client, h, 'C01', 'NL-M15'))
    ok(publish(client, h, 'C01'))
    c = db.get(AppraisalCycle, c01)
    assert c.goal_lock_date is not None and c.status == 'Published'          # BR-39.9: still locked until Closed (BR-39.6)
    assert 'close' in ok(client.get(f'/api/cycles/{c01}', headers=h))['allowed_actions']
    assert 'close' not in ok(client.get(f'/api/cycles/{c01}', headers=cahr))['allowed_actions']
    assert client.post(f'/api/cycles/{c01}/close', headers=cahr).status_code == 403
    out = ok(client.post(f'/api/cycles/{c01}/close', headers=h))
    assert out['status'] == 'Closed' and 'close' not in out['allowed_actions']


@pytest.mark.br('BR-22.1')
def test_seed_2025_is_normalized_by_the_suggestion_and_published(db):
    rows = db.scalars(select(GoalSheet).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
                      .where(AppraisalCycle.appraisal_year == 2025)).all()
    assert len(rows) == 43 and {g.status for g in rows} == {'Published'}
    for g in rows:
        assert g.final_score == min(D(10), max(D(1), g.pre_norm_score * (1 + g.norm_pct))).quantize(D('0.000001'))
    recs = db.scalars(select(NormalizationRecord).where(NormalizationRecord.cycle_code.like('CYC-2025%'))).all()
    assert len(recs) == 5 and {r.status for r in recs} == {'Confirmed'} and all(r.level_code == r.suggested_level for r in recs)
