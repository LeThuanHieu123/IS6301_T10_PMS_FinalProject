"""INC-5 goals given when the campus presses Apply at 2.2 (Apply Template Library to Employee, v19 decision 0022 B1) and
the exception list (brief INC-05 AC-2, AC-3): TS-08.1, TS-08.2, BR-13.1, BR-14.1, BR-14.2, BR-32.2, BR-02.5,
DR-20@INC-5, DR-24, PM-13, PM-15, PM-16."""
import datetime as dt

import pytest
from conftest import login
from inc5_helpers import (
    CAHR_C01,
    CAHR_C03,
    CAHR_C05,
    CHR_004,
    apply_all_new,
    apply_template,
    detail,
    go,
    lines,
    listing,
    redesignate,
    sheet,
)
from sqlalchemy import func, select

from app.data.goal_tables import GoalSheet
from app.data.system_tables import Notification
from app.scenarios.inc3_library import publish_2026
from app.services.access.hr_people import campus_hr, corporate_hr_for_campus
from app.services.goal import build

JAN14 = dt.date(2026, 1, 14)


def _ts08_data(client):
    """TS-08 test data: DES-SRT also in TPL-TCH (2 Published templates), DES-AST taken out of TPL-AST (none)."""
    h = login(client, CHR_004)
    redesignate(client, h, 'TPL-TCH', add=('DES-SRT',))
    redesignate(client, h, 'TPL-AST', remove=('DES-AST',))


def _given(db, org: str) -> int:
    return db.scalar(select(func.count()).select_from(GoalSheet).where(GoalSheet.calibration_pool == org, GoalSheet.status == 'Assigned'))


@pytest.mark.ts('TS-08.1')
@pytest.mark.br('BR-13.1', 'BR-14.1', 'BR-14.2', 'BR-32.2', 'BR-39.10')
@pytest.mark.req('DR-20@INC-5', 'PM-13', 'PM-15', 'PM-16', 'TR-goal_sheet.auto_assign_goal>assigned',
                 'TR-goal_sheet.auto_assign_goal>exception', 'TR-goal_sheet.manual_reassign_goal>assigned')
def test_ts08_1_duplicate_and_missing_template(client, db):
    publish_2026(db)
    _ts08_data(client)
    go(db, JAN14)
    c03 = login(client, CAHR_C03)
    chk = apply_template(client, c03, 'TPL-TCH', 'C03', check=True).json()['assign']
    assert [p['emp_code'] for p in chk['multiple']] == ['EMP-047']                  # DES-SRT: TPL-SRT + TPL-TCH
    assert [p['emp_code'] for p in chk['no_template']] == ['EMP-049']               # DES-AST taken out of TPL-AST
    assert chk['goal_due'] == '2026-02-28' and chk['not_applied'] > 0                 # other templates still New at C03
    assert db.scalar(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026')) is None          # check saves nothing
    apply_all_new(client, c03, 'C03')
    assert _given(db, 'C03') == 4                                                    # v20: Principal C03 has no goal sheet (DR-52)
    srt = sheet(db, 'EMP-047')
    assert (srt.status, srt.exception_reason, srt.template_code) == ('Exception', 'multiple_templates', None)
    row = next(r for r in listing(client, c03)['rows'] if r['emp_code'] == 'EMP-047')
    assert row['assign_result'] == 'Trùng template' and 'TPL-SRT, TPL-TCH' in row['exception_note'] and 'reassign' in row['allowed_actions']
    d = detail(client, c03, srt.goal_sheet_id)
    assert [c['template_code'] for c in d['choices']] == ['TPL-SRT', 'TPL-TCH']
    r = client.post(f'/api/goal-sheets/{srt.goal_sheet_id}/reassign', json={'template_code': 'TPL-SRT', 'revision': d['revision']},
                    headers=c03)
    assert r.status_code == 200, r.text
    db.refresh(srt)
    assert (srt.status, srt.template_code, srt.source_version) == ('Assigned', 'TPL-SRT', 'TPL-SRT v1 (C03, Applied)') and lines(db, srt)
    c05 = login(client, CAHR_C05)
    assert [p['emp_code'] for p in apply_template(client, c05, 'TPL-TCH', 'C05', check=True).json()['assign']['no_template']] == ['EMP-068']
    apply_all_new(client, c05, 'C05')
    ast = sheet(db, 'EMP-068')
    assert (ast.status, ast.exception_reason) == ('Exception', 'no_template')
    told = db.scalars(select(Notification).where(Notification.event_code == 'NO_TEMPLATE')).all()
    assert {n.recipient_emp for n in told if 'EMP-068' in n.body} == set(corporate_hr_for_campus(db, 'C05')) | set(campus_hr(db, 'C05'))
    no = client.post(f'/api/goal-sheets/{ast.goal_sheet_id}/reassign', json={'template_code': 'TPL-AST', 'revision': ast.revision},
                     headers=c05)
    assert no.status_code == 409 and no.json()['code'] == 'BR-14.2'                 # chưa có template: Corporate HR adds it


@pytest.mark.ts('TS-08.2')
@pytest.mark.req('DR-24')
def test_ts08_2_exception_after_mid_year_close_stays(client, db):
    publish_2026(db)
    _ts08_data(client)
    go(db, JAN14)
    apply_all_new(client, login(client, CAHR_C03), 'C03')
    apply_all_new(client, login(client, CAHR_C05), 'C05')
    go(db, dt.date(2026, 8, 1))
    c03, c05 = login(client, CAHR_C03), login(client, CAHR_C05)
    assert all(r['goal_sheet_id'] for r in listing(client, c05)['rows'])     # after 31/07 nobody waits "Chưa giao"
    srt = sheet(db, 'EMP-047')
    no = client.post(f'/api/goal-sheets/{srt.goal_sheet_id}/reassign', json={'template_code': 'TPL-SRT', 'revision': srt.revision},
                     headers=c03)
    assert no.status_code == 409 and no.json()['code'] == 'DR-24'
    assert (sheet(db, 'EMP-047').status, sheet(db, 'EMP-068').status) == ('Exception', 'Exception')


@pytest.mark.req('TR-goal_sheet.auto_assign_goal>assigned<exception')
def test_apply_again_after_corporate_hr_adds_the_template(client, db):
    """docx 4.5: Corporate HR goes back to SP1 and adds the designation; the campus presses Apply on that template (New
    again after the publish) and the Exception moves to Assigned."""
    publish_2026(db)
    _ts08_data(client)
    go(db, JAN14)
    c05 = login(client, CAHR_C05)
    apply_all_new(client, c05, 'C05')
    redesignate(client, login(client, CHR_004), 'TPL-AST', add=('DES-AST',))
    chk = apply_template(client, c05, 'TPL-AST', 'C05', check=True).json()['assign']
    assert chk['resolved'] == 1 and [p['emp_code'] for p in chk['multiple']] == ['EMP-066']
    assert apply_template(client, c05, 'TPL-AST', 'C05').status_code == 200
    gs = sheet(db, 'EMP-068')
    assert (gs.status, gs.template_code, gs.exception_reason) == ('Assigned', 'TPL-AST', None)
    assert len(db.scalars(select(GoalSheet).where(GoalSheet.emp_code == 'EMP-068', GoalSheet.cycle_code == 'CYC-2026')).all()) == 1


@pytest.mark.req('PM-13')
def test_only_campus_hr_applies_and_only_for_his_campus(client, db):
    publish_2026(db)
    go(db, JAN14)
    chr_ = login(client, CHR_004)
    rev = client.get('/api/templates/TPL-TCH', headers=login(client, CAHR_C01)).json()['campus']['revision']
    body = {'mode': 'follow', 'revision': rev}
    assert client.post('/api/templates/TPL-TCH/campus/C01/apply', json=body, headers=chr_).status_code == 403   # Corporate HR: R
    assert client.post('/api/templates/TPL-TCH/campus/C01/apply', json=body, headers=login(client, CAHR_C03)).status_code == 403
    assert db.scalar(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026')) is None


@pytest.mark.br('BR-02.5')
def test_every_kra_kpi_of_the_content_is_given():
    """BR-02.5 (docs v26): every KRA - KPI of the template becomes a goal line, in order. No KRA or KPI is 0% since v26
    (BR-02.1, DR-10 refuse it on save); a 0% line of an older content is still skipped (safety net of build.lines_of)."""
    rubric = [{'level_code': '1A', 'enabled': 'Y', 'range_from': '100', 'range_to': None, 'description': 'x'}]
    kpi = {'kpi_name': 'K', 'target': '1', 'unit': '%', 'progress_type': 'Percentage', 'direction': 'Higher', 'cumulative': 'N',
           'auto_rating': 'N', 'rubric': rubric}
    content = {'kras': [{'kra_code': 'KRA-01', 'kra_name': 'A', 'kra_weight': '90',
                         'kpis': [{**kpi, 'kpi_code': 'ACA-01', 'weight_in_kra': '99.99'}, {**kpi, 'kpi_code': 'ACA-02', 'weight_in_kra': '0.01'}]},
                        {'kra_code': 'KRA-02', 'kra_name': 'B', 'kra_weight': '10', 'kpis': [{**kpi, 'kpi_code': 'COM-01', 'weight_in_kra': '100'}]}]}
    assert [(x['kra_code'], x['kpi_code'], x['kra_order'], x['kpi_order']) for x in build.lines_of(content)] == [
        ('KRA-01', 'ACA-01', 1, 1), ('KRA-01', 'ACA-02', 1, 2), ('KRA-02', 'COM-01', 2, 1)]
    content['kras'][0]['kpis'][1]['weight_in_kra'], content['kras'][1]['kra_weight'] = '0', '0'                 # older content
    assert [x['kpi_code'] for x in build.lines_of(content)] == ['ACA-01']
