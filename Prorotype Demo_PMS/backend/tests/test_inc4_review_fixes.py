"""INC-4 fixes after review G4.4 (docs/reviews/G4_4_report.md): Reset To Default by part worked out by the backend (F1,
BR-07.2), rubric riêng of a KPI the campus adds and default rubric of an added KPI Number (F3, F10, DR-47@INC-4), campus
phụ trách first in the tab Chờ duyệt (F2, DR-06), Apply says its status before saving (F9), campus rubrics always
belong to a bản campus (physical_overrides foreign key 'scope = mã campus')."""
from decimal import Decimal

import pytest
from conftest import login
from inc4_helpers import CAHR_C02, CAHR_C04, CHR_007, apply, campus, content_of, detail, form_of, levels, propose, publish_2026, requests_2026
from sqlalchemy import select

from app.data.campus_tables import CampusRequest
from app.data.template_tables import CampusTemplate, RubricLine
from app.services.campus import items, state


def _reset(client, h, code, org, kpi, part, lv):
    return client.post(f'/api/templates/{code}/campus/{org}/rubric-reset', json={'kpi_code': kpi, 'part': part, 'levels': lv}, headers=h)


@pytest.mark.br('BR-07.2')
def test_reset_by_part_keeps_the_other_part(client, db):
    publish_2026(db)
    h = login(client, CAHR_C02)
    d = detail(client, h, 'TPL-TCH')
    lv = levels(d, 'COM-01')
    lv[0]['range_from'], lv[0]['description'] = 4.6, 'Campus C02: từ 4.6'
    only_range = _reset(client, h, 'TPL-TCH', 'C02', 'COM-01', 'range', lv).json()
    assert (only_range[0]['range_from'], only_range[0]['description']) == (4.8, 'Campus C02: từ 4.6')
    only_desc = _reset(client, h, 'TPL-TCH', 'C02', 'COM-01', 'description', lv).json()
    assert only_desc[0]['range_from'] == 4.6 and only_desc[0]['description'] == levels(d, 'COM-01')[0]['description']
    both = _reset(client, h, 'TPL-TCH', 'C02', 'COM-01', 'both', lv).json()
    assert both == [{**x, 'range_from': None if x['range_from'] is None else float(x['range_from'])} for x in levels(d, 'COM-01')]
    assert _reset(client, h, 'TPL-TCH', 'C01', 'COM-01', 'both', []).status_code == 403          # not his campus


@pytest.mark.br('BR-10.1', 'BR-06.2', 'BR-08.2')
@pytest.mark.req('DR-47@INC-4')
def test_added_kpi_gets_rubric_chung_and_may_have_its_own(client, db):
    publish_2026(db)
    h = login(client, CAHR_C04)
    d = detail(client, h, 'TPL-AST')
    start = _reset(client, h, 'TPL-AST', 'C04', 'ACA-03', 'both', []).json()                    # ACA-03: Number, target 0.5
    chung = state.latest(db, 'TPL-AST')['rubric']
    for got, pct in zip(start, chung, strict=True):
        want = None if pct['range_from'] is None else float(Decimal(pct['range_from']) * Decimal('0.5') / 100)
        assert got['range_from'] == want                                                      # % of the rubric chung × target
    form = form_of(content_of(d), {'KRA-01': '40', 'KRA-04': '5'}, add={})          # 40 + 30 + 5 + 10 + 15 = 100% (no KRA at 0%, v26)
    form['kras'].append({'kra_code': 'KRA-02', 'kra_weight': '15', 'kpis': [{'kpi_code': 'ACA-03', 'weight_in_kra': '100'}]})
    own = [{**x, 'description': x['description'] + ' (C04)'} for x in start]
    form['rubrics'] = {'ACA-03': own}
    out = propose(client, h, 'TPL-AST', 'C04', form, d['campus']['revision'])
    assert out.status_code == 200, out.text
    proposal = items.kpis(db.get(CampusRequest, out.json()['req_code']).proposal)
    assert proposal['ACA-03'][1]['rubric'][0]['description'].endswith('(C04)')


@pytest.mark.req('DR-06')
def test_pending_tab_puts_the_campus_in_charge_first(client, db):
    requests_2026(db)                                                    # REQ-005 of C03 waiting
    h2 = login(client, CAHR_C02)
    d = detail(client, h2, 'TPL-NAS')
    assert propose(client, h2, 'TPL-NAS', 'C02', form_of(content_of(d), {'OPS-01': '50', 'OPS-02': '20'}), d['campus']['revision']).status_code == 200
    nam = login(client, CHR_007)                                         # campus phụ trách C02: TPL-NAS (C02 waiting) first
    tab = client.get('/api/campus-requests', headers=nam).json()
    assert tab['waiting_templates'] == 2 and [g['template_code'] for g in tab['groups']] == ['TPL-NAS', 'TPL-TCH', 'TPL-AST']
    khanh = login(client, 'khanh.vq.009@growthgroup.demo')               # campus phụ trách C03: TPL-TCH (C03 waiting) first
    assert [g['template_code'] for g in client.get('/api/campus-requests', headers=khanh).json()['groups']] == ['TPL-TCH', 'TPL-NAS', 'TPL-AST']


@pytest.mark.br('BR-40.4', 'BR-40.6')
def test_apply_check_says_the_status_after_and_saves_nothing(client, db):
    requests_2026(db)
    h2 = login(client, CAHR_C02)
    c = campus(client, h2, 'TPL-TCH')
    chk = client.post('/api/templates/TPL-TCH/campus/C02/apply', json={'mode': 'original', 'revision': c['revision'], 'check': True},
                      headers=h2).json()
    assert (chk['status_after'], chk['part']) == ('Applied', 0)
    assert chk['resubmit'] == {'count': 1, 'due': '2026-04-27',            # INC-5 BR-39.5: EMP-039 (TPL-TCH C02) Submit lại, 20/04 + 7
                               'text': '1 nhân viên đang có goal sheet TPL-TCH ở C02 sẽ phải Submit lại, hạn 27/04/2026 (BR-39.5)'}
    assert chk['assign']['assign_total'] == 0 and chk['assign']['cycle'] == 'CYC-2026'   # v19: nobody new to give goals to
    assert campus(client, h2, 'TPL-TCH')['current'] == 'v1 + phần riêng (1)'  # nothing saved
    assert apply(client, h2, 'TPL-TCH', 'C02', 'original', c['revision']).json() == {'status_after': 'Applied', 'part': 0, 'resubmit': None,
                                                                                    'assign': None}


def test_campus_rubrics_always_belong_to_a_bản_campus(client, db):
    """physical_overrides foreign_keys: rubric_line scope = mã campus → (template_code, scope) is a campus_template and
    the KPI is in its bản đang dùng (no database key for it, the services keep it)."""
    requests_2026(db)
    rows = list(db.scalars(select(RubricLine).where(RubricLine.scope != 'Global')))
    assert {(r.template_code, r.scope, r.kpi_code) for r in rows} == {('TPL-TCH', 'C02', 'COM-01')}
    for r in rows:
        ct = db.scalar(select(CampusTemplate).where(CampusTemplate.template_code == r.template_code, CampusTemplate.org_code == r.scope))
        assert ct is not None and r.kpi_code in items.kpis(state.current(db, ct))
