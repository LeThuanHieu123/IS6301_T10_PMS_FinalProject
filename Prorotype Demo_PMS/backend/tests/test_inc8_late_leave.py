"""INC-8 late entries and leavers (brief INC-08 "INC-8" AC-n5, AC-n2; BR-44.4, DR-25, DR-26, DR-43, BR-13.4, BR-13.5,
BR-19.2; TS-32.2, TS-35.3)."""
import datetime as dt
from decimal import Decimal

import pytest
from inc8_helpers import CHR_004, CHR_007, apply_pool, board, go, late, login, member, ok, publish, sheet, told, user

from app.data.access_tables import UserAccount
from app.scenarios import yearend_l1_steps as steps
from app.scenarios.inc4_campus import requests_2026
from app.scenarios.inc5_goal import submit_as_employee
from app.services.access.hr_people import corporate_hr_for_campus

D = Decimal


@pytest.mark.br('BR-44.4')
@pytest.mark.ts('TS-32.2')
@pytest.mark.req('DR-25', 'DR-26', 'DR-43@INC-8')
def test_late_l1_rating_enters_pre_normalized_without_the_pool_level(client, db):
    """12/12: C04 has a level (+15%); 13/12 the L1 EMP-056 submits EMP-059: she enters the pool Pre-Normalized, flag Mới vào
    pool, no level (null), the suggestion is recomputed on 6 people; Corporate HR of C04 is told (EMP-011 is in charge of C04,
    EMP-003 of every campus), publish waits until Corporate HR applies a level again."""
    late(db, dt.date(2026, 12, 12))
    h = login(client, CHR_004)
    b = ok(apply_pool(client, h, 'C04', 'NL-P15'))
    assert b['people'] == 5 and [w['emp_code'] for w in b['waiting']] == ['EMP-059']
    r = publish(client, h, 'C04')
    assert r.status_code == 409 and r.json()['code'] == 'BR-44.5'                       # TS-32.2: 12/12 blocked
    before = {n.id for n in told(db, 'NORMALIZATION_START')}
    go(db, dt.date(2026, 12, 13))
    assert steps.rate_l1(db, sheet(db, 'EMP-059')) is True
    db.expire_all()
    new = {n.recipient_emp for n in told(db, 'NORMALIZATION_START') if n.id not in before}
    assert new == set(corporate_hr_for_campus(db, 'C04')) and 'EMP-011' in new          # DR-43: exactly those in charge of C04
    c01 = set(corporate_hr_for_campus(db, 'C01'))                                        # DR-43 example: C01 → EMP-003 … 006
    assert {'EMP-003', 'EMP-004', 'EMP-005', 'EMP-006'} <= c01 and 'EMP-011' not in c01
    b = board(client, h, 'C04')
    m = member(b, 'EMP-059')
    assert (m['status'], m['late_entry'], m['pct'], m['post_score']) == ('Pre-Normalized', True, None, None)
    assert b['people'] == 6 and D(b['pool_mean']) == D('4.3') and D(b['suggested_pct']) == D('0.15')
    info = b['publish_info']                        # CR-033: counted for the confirm box, no longer a block (decision 0035 B5)
    assert (info['pending'], info['normalized'], info['block']) == (1, 5, None) and 'publish' in b['allowed_actions']
    assert info['pool_level']['level_code'] == 'NL-P15' and 'emp_codes' not in info
    b = ok(apply_pool(client, h, 'C04', 'NL-P15', 'Áp lại cho người mới vào pool'))
    m = member(b, 'EMP-059')
    assert (m['status'], m['late_entry'], D(m['post_score']), m['post_level']) == ('Normalized', False, D('8.395'), '2A')
    assert ok(publish(client, h, 'C04'))['cycle_status'] == 'Published'


@pytest.mark.ts('TS-32.2')
@pytest.mark.br('BR-44.5')
def test_ts32_2_c04_publish_blocked_on_12_12_allowed_on_16_12(client, db):
    late(db, dt.date(2026, 12, 12))
    h = login(client, CHR_004)
    ok(apply_pool(client, h, 'C04', 'NL-P15'))
    r = publish(client, h, 'C04')
    info = board(client, h, 'C04')['publish_info']              # CR-033: a count and the latest date, never the codes
    assert r.status_code == 409 and (info['waiting'], info['l1_last_date'], info['block']['code']) == (1, '2026-12-15', 'BR-44.5')
    go(db, dt.date(2026, 12, 16))                                                       # EMP-059 → YE Manager-Missing
    db.expire_all()
    b = board(client, h, 'C04')
    assert b['waiting'] == [] and [m['emp_code'] for m in b['missing']] == ['EMP-059'] and b['publish_info']['block'] is None
    out = ok(publish(client, h, 'C04'))
    assert out['cycle_status'] == 'Published' and sheet(db, 'EMP-059').status == 'YE Manager-Missing'


@pytest.mark.br('BR-13.5', 'BR-19.2')
@pytest.mark.ts('TS-35.3')
def test_ts35_3_leaver_before_publish_leaves_the_pool(client, db):
    """EMP-048 (L1 rating done, pool C03 not published) goes Inactive: out of C03 (5 people, 5.84, still −5%), the goal sheet
    keeps its status, no final rating after publish, the account is locked."""
    late(db)
    h = login(client, CHR_004)
    assert board(client, h, 'C03')['people'] == 6
    r = client.post('/api/demo/hrms/employee-change', json={'emp_code': 'EMP-048', 'status': 'Inactive'}, headers=login(client, CHR_007))
    assert r.status_code == 200, r.text
    db.expire_all()
    b = board(client, h, 'C03')
    assert b['people'] == 5 and 'EMP-048' not in {m['emp_code'] for m in b['members']}
    assert D(b['pool_mean']) == D('5.84') and D(b['gap']) == D('-0.058219') and D(b['suggested_pct']) == D('-0.05')
    ok(apply_pool(client, h, 'C03', 'NL-M05'))
    ok(publish(client, h, 'C03'))
    gs = sheet(db, 'EMP-048')
    assert (gs.status, gs.final_level, gs.published_date) == ('Pre-Normalized', None, None)
    assert db.query(UserAccount).filter_by(emp_code='EMP-048').one().status == 'Locked'


@pytest.mark.br('BR-13.4', 'BR-19.2')
def test_mid_cycle_joiner_is_in_the_pool_like_everybody(client, db):
    """BR-13.4: EMP-080 joins C03 on 15/06 (before 31/07), self and L1 rate at Year-End; from 01/12 she is in pool C03 like
    everybody. People still waiting for the L1 are not in the pool (BR-19.2)."""
    requests_2026(db)
    go(db, dt.date(2026, 6, 15))
    hr = login(client, user(db, 'EMP-007'))
    assert client.post('/api/demo/hrms/changesets/teacher-a-c03', headers=hr).status_code == 200
    assert client.post('/api/accounts', json={'emp_code': 'EMP-080', 'manual_roles': [], 'campuses': []}, headers=hr).status_code == 200
    go(db, dt.date(2026, 6, 20))
    submit_as_employee(db, sheet(db, 'EMP-080'))
    go(db, dt.date(2026, 10, 5))
    steps.rate_self(db, sheet(db, 'EMP-080'))
    steps.rate_l1(db, sheet(db, 'EMP-080'))
    go(db, dt.date(2026, 12, 1))
    db.expire_all()
    b = board(client, login(client, CHR_004), 'C03')
    assert member(b, 'EMP-080')['status'] == 'Pre-Normalized' and b['people'] == 1
    assert 'EMP-080' not in {w['emp_code'] for w in b['waiting']} and len(b['waiting']) > 0     # the others still wait
