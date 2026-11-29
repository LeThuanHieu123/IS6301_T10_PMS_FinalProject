"""INC-5 who sees which goal sheet (brief INC-05 AC-7): TS-37.1, BR-36.9, DR-29, DR-36, DR-40@INC-5, PM-16 (Corporate HR
gives goals again only on goal sheets of a Campus HR), PM-17."""
import datetime as dt

import pytest
from conftest import login
from inc5_helpers import (
    CAHR_C01,
    CAHR_C01_B,
    CAHR_C02,
    CAHR_C03,
    CHR_004,
    CHR_011,
    EMP_022,
    L1_020,
    L1_036,
    apply_all_new,
    detail,
    go,
    goals_2026,
    listing,
    redesignate,
    sheet,
)

from app.scenarios.inc3_library import publish_2026  # noqa: E402


@pytest.mark.ts('TS-37.1')
@pytest.mark.br('BR-36.9')
@pytest.mark.req('DR-29', 'DR-40@INC-5', 'PM-17')
def test_ts37_1_campus_hr_never_sees_another_campus_hr_goal_sheet(client, db):
    goals_2026(db)
    assert {sheet(db, e).created_by for e in ('EMP-027', 'EMP-074', 'EMP-075')} == {'EMP-027'}   # Apply included them (BR-36.9)
    h = login(client, CAHR_C01)
    rows = {r['emp_code']: r for r in listing(client, h)['rows']}
    assert 'EMP-074' not in rows and 'EMP-075' not in rows and rows['EMP-027']['relation'] == 'Của tôi'
    assert len(rows) == 19 - 3 + 1                                         # C01: 19 goal sheets (v20), minus 3 Campus HR, plus his own
    hidden = client.get(f'/api/goal-sheets/{sheet(db, "EMP-075").goal_sheet_id}', headers=h)
    assert hidden.status_code == 403
    own = detail(client, h, sheet(db, 'EMP-027').goal_sheet_id)
    assert own['owner'] and own['relation'] == 'Của tôi' and 'reassign' not in own['allowed_actions'] and 'reassign' not in own['blocked']
    other = {r['emp_code'] for r in listing(client, login(client, CAHR_C01_B))['rows']}
    assert {'EMP-027', 'EMP-075'}.isdisjoint(other) and 'EMP-074' in other and len(other) == 17       # DR-40: same rights
    corp = {r['emp_code'] for r in listing(client, login(client, CHR_004), 'CYC-2026')['rows']}
    assert {'EMP-027', 'EMP-074', 'EMP-075'} <= corp and len(corp) == 43


@pytest.mark.req('DR-36')
def test_one_list_with_the_relation_of_each_row(client, db):
    goals_2026(db)
    hr = listing(client, login(client, CAHR_C02))
    assert hr['relations'] == ['Campus mình', 'Của tôi'] and hr['rows'][0]['emp_code'] == 'EMP-041'      # own row first (0024 B5)
    l1 = listing(client, login(client, L1_020))                       # Coordinator C01: L1 + Employee
    assert l1['relations'] == ['Của tôi', 'Direct report'] and [r['relation'] for r in l1['rows']][0] == 'Của tôi'
    assert listing(client, login(client, L1_036))['relations'] == ['Direct report']   # Principal: L1 only (DR-52)
    me = listing(client, login(client, EMP_022))
    assert [r['emp_code'] for r in me['rows']] == ['EMP-022'] and 'apply' not in me      # no Apply at menu 3 (0022 B1)
    old = listing(client, login(client, EMP_022), 'CYC-2025')
    assert old['cycle'] == 'CYC-2025' and old['rows'][0]['goal_sheet_id'] == 'GS-2025-022'
    assert client.get(f'/api/goal-sheets/{sheet(db, "EMP-021").goal_sheet_id}', headers=login(client, EMP_022)).status_code == 403


@pytest.mark.req('PM-16', 'DR-29')
def test_corporate_hr_reassigns_only_goal_sheets_of_a_campus_hr(client, db):
    """DES-HRE added to TPL-ADM: every Campus HR is "trùng template" (TPL-ADM, TPL-NAS); Corporate HR gives them goals
    again (DR-29), Campus HR cannot even open them; a duplicate of another person stays with the Campus HR."""
    publish_2026(db)
    chr_ = login(client, CHR_004)
    redesignate(client, chr_, 'TPL-ADM', add=('DES-HRE',))
    redesignate(client, chr_, 'TPL-TCH', add=('DES-SRT',))
    go(db, dt.date(2026, 1, 14))
    apply_all_new(client, login(client, CAHR_C03), 'C03')
    hre = sheet(db, 'EMP-077')
    assert (hre.status, hre.exception_reason) == ('Exception', 'multiple_templates')
    c03 = login(client, CAHR_C03)
    assert client.post(f'/api/goal-sheets/{hre.goal_sheet_id}/reassign', json={'template_code': 'TPL-NAS', 'revision': hre.revision},
                       headers=c03).status_code == 403
    srt = sheet(db, 'EMP-047')
    corp = login(client, CHR_011)
    no = client.post(f'/api/goal-sheets/{srt.goal_sheet_id}/reassign', json={'template_code': 'TPL-SRT', 'revision': srt.revision},
                     headers=corp)
    assert no.status_code == 409 and no.json()['code'] == 'PM-16'
    ok = client.post(f'/api/goal-sheets/{hre.goal_sheet_id}/reassign', json={'template_code': 'TPL-NAS', 'revision': hre.revision},
                     headers=corp)
    assert ok.status_code == 200, ok.text
    assert sheet(db, 'EMP-077').status == 'Assigned'
