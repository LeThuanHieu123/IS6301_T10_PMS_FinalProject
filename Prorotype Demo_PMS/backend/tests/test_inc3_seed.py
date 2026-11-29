"""INC-3 sample data (CR-001 row 1, AC-1): library, rating scale, 9 templates Draft on 01/01/2026, rubric of Rubric_Custom;
scenario S-TPL2026 (8 templates Published v1 by EMP-004 on 05/01/2026, 5 campus rows New each)."""
import datetime as dt

import pytest
from conftest import login
from inc3_helpers import CHR, kpi_of, kra_of, publish_2026
from sqlalchemy import func, select

from app.data.library_tables import Kpi
from app.data.template_tables import CampusTemplate, RubricLine, TemplateKpiLine


def test_library_matches_kpi_library_sheet(client):
    rows = client.get('/api/kpis', headers=login(client, CHR)).json()['rows']
    by = {r['kpi_code']: r for r in rows}
    assert len(rows) == 24 and sum(r['status'] == 'Active' for r in rows) == 22
    assert (by['COM-04']['status'], by['ACA-06']['status']) == ('Draft', 'Inactive')
    assert (by['COM-04']['target'], by['ACA-06']['target']) == (4, 80)          # blank in the sheet, filled (CR-014 mục 2)
    assert all(r['target'] is not None for r in rows)                          # target required (Data_Dictionary)
    assert {c for c, r in by.items() if r['cumulative'] == 'Y'} == {'ACA-05', 'COM-03', 'ADM-01', 'FIN-01', 'OPS-02'}
    assert (by['COM-01']['target'], by['COM-01']['progress_type'], by['COM-01']['achievement_input'], by['COM-01']['data_source']) \
        == (4.2, 'Number', 'Automation', 'Công cụ khảo sát')
    assert (by['FIN-01']['direction'], by['ACA-01']['template_count']) == ('Lower', 4)
    kras = client.get('/api/kras', headers=login(client, CHR)).json()['rows']
    assert [k['kra_code'] for k in kras] == [f'KRA-0{i}' for i in range(1, 10)]


@pytest.mark.br('BR-03.1')
def test_library_has_no_weight_and_kra_has_no_rubric(client, db):
    assert 'weight' not in ' '.join(Kpi.__table__.columns.keys())
    d = client.get('/api/kras', headers=login(client, CHR)).json()['rows'][0]
    assert set(d) == {'kra_code', 'kra_name', 'description', 'status', 'kpi_count', 'addable', 'allowed_actions', 'blocked', 'created', 'updated'}
    rubric_keys = set(db.execute(select(RubricLine.template_code, RubricLine.kpi_code)).all())
    lines = set(db.execute(select(TemplateKpiLine.template_code, TemplateKpiLine.kpi_code)).all())
    assert rubric_keys == lines                      # rubric only per KPI line of a template, never per KRA


@pytest.mark.br('BR-03.2')
@pytest.mark.req('DR-20')
def test_templates_are_draft_on_reset_with_two_tier_weights(client):
    h = login(client, CHR)
    rows = {r['template_code']: r for r in client.get('/api/templates', headers=h).json()['rows']}
    assert len(rows) == 8 and {r['status'] for r in rows.values()} == {'Draft'}          # v20 (CR-023): TPL-LDR gone
    assert rows['TPL-NAS']['designation_codes'] == ['DES-ACC', 'DES-ADE', 'DES-CSL', 'DES-EA', 'DES-EXO', 'DES-FAC', 'DES-HRE', 'DES-ITS', 'DES-LAB',
                                                    'DES-LIB', 'DES-NURSE', 'DES-PUR', 'DES-REC', 'DES-SECM', 'DES-TRN']
    assert rows['TPL-DRAFT']['designation_codes'] == [] and (rows['TPL-COOR']['kra_count'], rows['TPL-COOR']['kpi_count']) == (6, 11)
    tch = client.get('/api/templates/TPL-TCH', headers=h).json()
    assert kpi_of(tch, 'ACA-03')['effective_weight'] == 21.0           # 35% × 60% (BR-03.2 example)
    assert kpi_of(tch, 'VB-02')['effective_weight'] == 2.0             # 10% × 20% (docx 6.4)
    assert (tch['kra_total'], tch['effective_total'], tch['weight_problems']) == (100.0, 100.0, [])
    draft = client.get('/api/templates/TPL-DRAFT', headers=h).json()
    assert draft['kra_total'] == 80.0 and kra_of(draft, 'KRA-07')['kpi_total'] == 100.0


def test_rubric_of_rubric_custom_is_loaded(client):
    h = login(client, CHR)
    d = {c: client.get(f'/api/templates/{c}', headers=h).json() for c in ('TPL-AST', 'TPL-TCH')}
    customized = sum(p['rubric_status'] == 'Customized' for t in d.values() for k in t['kras'] for p in k['kpis'])
    assert customized == 5 + 6          # Template_KPI column Rubric; TPL-AST ACA-02, COM-02, COM-03, VB-04 follow the rubric chung (CR-011)
    assert (d['TPL-AST']['rubric_chung']['rubric_status'], d['TPL-TCH']['rubric_chung']['rubric_status']) == ('Customized', 'Default')
    aca01 = kpi_of(d['TPL-TCH'], 'ACA-01')['rubric']
    assert (aca01[0]['range_from'], aca01[0]['is_default_range'], aca01[0]['is_default_desc']) == (130.0, 'Y', 'N')
    com01 = kpi_of(d['TPL-TCH'], 'COM-01')['rubric']
    assert [(lv['level_code'], lv['range_from'], lv['range_to']) for lv in com01[3:6]] == [('2B', 4.2, 4.4), ('3A', 4.2, 4.2), ('3B', 4.0, 4.2)]
    ast = kpi_of(d['TPL-AST'], 'VB-04')['rubric']
    assert (ast[0]['enabled'], ast[0]['merged_into'], ast[1]['eff_from'], ast[1]['eff_to']) == ('N', '1B', 110.0, None)
    assert kpi_of(d['TPL-AST'], 'VB-04')['rubric_status'] == 'Default'
    assert kpi_of(d['TPL-TCH'], 'ACA-02')['rubric_status'] == 'Default'


@pytest.mark.req('TR-campus_template.publish_template>new', 'TR-template.publish_template>published')
def test_scenario_s_tpl2026_publishes_the_7_templates_of_the_sheet(client, db):
    publish_2026(db)
    h = login(client, CHR)
    rows = {r['template_code']: r for r in client.get('/api/templates', headers=h).json()['rows']}
    published = [c for c, r in rows.items() if r['status'] == 'Published']
    assert len(published) == 7 and rows['TPL-DRAFT']['status'] == 'Draft'
    assert {(r['version'], r['published_by'], r['published_date']) for c, r in rows.items() if c in published} \
        == {(1, 'Phạm Đức Long', '2026-01-05')}
    assert db.scalar(select(func.count()).select_from(CampusTemplate).where(CampusTemplate.status == 'New')) == 35
    tch = client.get('/api/templates/TPL-TCH', headers=h).json()
    assert [(c['org_code'], c['status'], c['base_version']) for c in tch['campuses']] == [(f'C0{i}', 'New', 1) for i in range(1, 6)]
    assert tch['shown_version'] == 1 and tch['allowed_actions'] == ['revoke']
    assert dt.date.fromisoformat(tch['published_date']) == dt.date(2026, 1, 5)
