"""CR-022 / CR-023 at menu 3 (decision 0024): the cycle selector shows the cycle name, Corporate HR gets a campus selector,
the reader's own goal sheet comes first, "Không được giao" has its own card (N1), and the leaders (Principal, Vice
Principal) get no goal sheet but stay L1 of their people (DR-52)."""
import datetime as dt

import pytest
from conftest import login
from inc5_helpers import CAHR_C02, CAHR_C03, CAHR_C05, CHR_004, EMP_022, apply_template, go, goals_2026, listing, people_of, sheet

from app.scenarios.inc3_library import publish_2026

VP_C01 = 'phat.th.018@growthgroup.demo'       # EMP-018 Vice Principal C01, L1 of the 2 Coordinators of C01
LEADERS = ('EMP-017', 'EMP-018', 'EMP-036', 'EMP-045', 'EMP-055', 'EMP-064')


@pytest.mark.req('DR-52')
def test_leaders_get_no_goal_sheet_but_stay_l1(client, db):
    goals_2026(db)
    assert all(sheet(db, e) is None and sheet(db, e, 2025) is None for e in LEADERS)
    assert (sheet(db, 'EMP-020').l1_emp_code, sheet(db, 'EMP-037').l1_emp_code) == ('EMP-018', 'EMP-036')
    vp = listing(client, login(client, VP_C01))
    assert {r['emp_code'] for r in vp['rows']} == {'EMP-020', 'EMP-024'} and vp['relations'] == ['Direct report']
    c03 = listing(client, login(client, CAHR_C03))
    assert 'EMP-045' not in {r['emp_code'] for r in c03['rows']} and len(c03['rows']) == 5      # 6 people minus another Campus HR


@pytest.mark.req('DR-36')
def test_cycle_names_campus_selector_and_own_row_first(client, db):
    goals_2026(db)
    corp = listing(client, login(client, CHR_004))
    assert corp['cycles'][0] == {'code': 'CYC-2026', 'name': 'Appraisal Year 2026'}
    assert [c['code'] for c in corp['campuses']] == ['C01', 'C02', 'C03', 'C04', 'C05'] and all(c['name'] for c in corp['campuses'])
    hr = listing(client, login(client, CAHR_C02))
    assert hr['campuses'] == [] and hr['rows'][0]['emp_code'] == 'EMP-041' and hr['rows'][0]['relation'] == 'Của tôi'
    me = listing(client, login(client, EMP_022))
    assert me['campuses'] == [] and [c['code'] for c in me['cycles']] == ['CYC-2026', 'CYC-2025']


@pytest.mark.br('BR-13.3')
def test_khong_duoc_giao_rows_have_their_own_card(client, db):
    """N1 of recheck CR020_1: C05 never Applies TPL-NAS. Until 31/07 its people are "Chưa giao" on the card pending; from
    01/08 they are "Không được giao" on their own card not_given, no longer in "Chưa giao - Trùng"."""
    publish_2026(db)
    go(db, dt.date(2026, 1, 14))
    h = login(client, CAHR_C05)
    for t in client.get('/api/templates', headers=h).json()['rows']:
        if t['status'] == 'New' and t['template_code'] != 'TPL-NAS':
            assert apply_template(client, h, t['template_code'], 'C05').status_code == 200
    nas = set(people_of(db, 'C05', 'TPL-NAS'))
    before = [r for r in listing(client, login(client, CAHR_C05))['rows'] if r['emp_code'] in nas]
    assert before and {(r['assign_result'], r['card']) for r in before} == {('Chưa giao', 'pending')}
    go(db, dt.date(2026, 8, 1))
    after = [r for r in listing(client, login(client, CAHR_C05))['rows'] if r['emp_code'] in nas]
    assert {(r['assign_result'], r['card']) for r in after} == {('Không được giao', 'not_given')}
