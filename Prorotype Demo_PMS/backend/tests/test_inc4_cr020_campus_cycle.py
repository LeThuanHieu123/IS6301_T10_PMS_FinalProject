"""CR-020 (decision 0022, docs v19), the part of menu 2.2: an approved request waits for the Campus HR to press Apply
(Approved, then Applied with its part), the template at a campus is one row per cycle and activating a new cycle makes
it New carrying the campus version of the cycle before (BR-40.7, TS-40.1). The goals given by the Apply are in
test_inc5_cr020_apply_goals.py."""
import datetime as dt

import pytest
from conftest import login
from inc4_helpers import CAHR_C02, CHR_007, content_of, detail, form_of, lowered_com01, propose
from inc5_helpers import apply_template, go, people_of, sheet, told
from sqlalchemy import select

from app.data.config_tables import AppraisalCycle
from app.data.system_tables import AuditLog
from app.data.template_tables import CampusTemplate
from app.scenarios.inc3_library import publish_2026
from app.scenarios.inc4_campus import campus_2026
from app.services.access.hr_people import campus_hr


def _campus(client, h, code: str, cycle: str | None = None) -> dict:
    r = client.get(f'/api/templates/{code}' + (f'?cycle={cycle}' if cycle else ''), headers=h)
    assert r.status_code == 200, r.text
    return r.json()['campus']


@pytest.mark.ts('TS-07.1')
@pytest.mark.br('BR-39.2', 'BR-40.1', 'BR-06.2')
@pytest.mark.req('TR-campus_template.approve_request>approved', 'TR-campus_template.apply_campus_version>applied',
                 'TR-rubric.apply_campus_version>customized', 'PM-12')
def test_cr020_approved_request_waits_forapply_template(client, db):
    """decision 0022 B2, B5: REQ-001 approved on 10/01: TPL-TCH at C02 is Approved, the bản đang dùng does not change, no
    goal sheet yet, the Campus HR of C02 are told; pressing Apply (bản đã duyệt) makes it Applied with rubric COM-01 riêng."""
    publish_2026(db)
    go(db, dt.date(2026, 1, 10))
    h = login(client, CAHR_C02)
    tch = detail(client, h, 'TPL-TCH')
    form = {**form_of(content_of(tch)), 'rubrics': {'COM-01': lowered_com01(tch)}}
    sent = propose(client, h, 'TPL-TCH', 'C02', form, tch['campus']['revision'])
    assert sent.status_code == 200, sent.text
    req = sent.json()['req_code']
    assert client.post(f'/api/campus-requests/{req}/approve', json={'comment': 'Đồng ý'}, headers=login(client, CHR_007)).status_code == 200
    c = _campus(client, h, 'TPL-TCH')
    assert (c['status'], c['has_current'], c['approved_request']) == ('Approved', False, req)
    assert 'apply_approved' in c['allowed_actions'] and 'apply' not in c['allowed_actions']
    assert {n.recipient_emp for n in told(db, 'REQUEST_APPROVED')} == set(campus_hr(db, 'C02'))
    teachers = people_of(db, 'C02', 'TPL-TCH')
    assert all(sheet(db, e) is None for e in teachers)
    out = apply_template(client, h, 'TPL-TCH', 'C02', 'approved')
    assert out.status_code == 200, out.text
    assert (out.json()['status_after'], out.json()['part']) == ('Applied', 1)
    assert {sheet(db, e).status for e in teachers} == {'Assigned'}
    assert db.scalar(select(AuditLog).where(AuditLog.entity == 'Rubric', AuditLog.event == 'apply_campus_version')) is not None


@pytest.mark.ts('TS-40.1')
@pytest.mark.br('BR-40.7', 'BR-41.1')
@pytest.mark.req('TR-campus_template.activate_cycle>new')
def test_ts40_1_new_cycle_carries_the_campus_version(client, db):
    """decision 0022 B2 (cách 2): C02 used TPL-TCH v1 + rubric COM-01 riêng in 2026; activating CYC-2027 makes every
    Published template New at C02 in 2027, TPL-TCH carrying v1 + COM-01; Apply needs no approval and gives goals 2027;
    2026 stays as it was, only looked at."""
    campus_2026(db)
    go(db, dt.date(2026, 4, 25))
    assert client.post('/api/policies/POL-2027/toggle', json={'active': True}, headers=login(client, CHR_007)).status_code == 200
    h = login(client, CAHR_C02)
    src = db.scalar(select(AppraisalCycle).where(AppraisalCycle.cycle_code == 'CYC-2026', AppraisalCycle.org_code == 'C02'))
    form = client.get(f'/api/cycles/{src.id}/clone-preview?year=2027', headers=h).json()
    new = client.post('/api/cycles', json=form, headers=h).json()
    assert client.post(f'/api/cycles/{new["id"]}/activate', headers=h).status_code == 200
    rows = list(db.scalars(select(CampusTemplate).where(CampusTemplate.org_code == 'C02', CampusTemplate.cycle_id == new['id'])))
    assert len(rows) == 7 and {r.status for r in rows} == {'New'}
    c = _campus(client, h, 'TPL-TCH')
    assert (c['cycle_code'], c['status'], c['carried'], c['current'], c['working']) == ('CYC-2027', 'New', 'v1 + phần riêng (1)', None, True)
    assert 'apply' in c['allowed_actions']
    out = apply_template(client, h, 'TPL-TCH', 'C02')
    assert out.status_code == 200, out.text
    assert (out.json()['status_after'], out.json()['part']) == ('Applied', 1)
    teacher = people_of(db, 'C02', 'TPL-TCH')[0]
    new, old = sheet(db, teacher, 2027), sheet(db, teacher, 2026)
    assert new.status == 'Assigned' and new.goal_sheet_id != old.goal_sheet_id and old.source_version == 'TPL-TCH v1 (C02, Applied)'
    old = _campus(client, h, 'TPL-TCH', 'CYC-2026')
    assert (old['status'], old['working'], old['allowed_actions']) == ('Applied', False, [])
    assert 'chỉ xem' in old['blocked']['propose']
