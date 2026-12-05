"""Docs v26 (decision 0032 F1, CR-029 vòng 3): every KRA and every KPI in its KRA weighs more than 0 up to 100%; 0% is
refused on save, in the template of Corporate HR (a Draft save too) and in the campus version of Campus HR (check and
send; there is no draft, BR-41.2) (BR-02.1, DR-10, TS-19.1). Every KRA is checked inside (BR-02.4). The sample data has
no KRA or KPI at 0% anywhere: template lines, published versions, campus versions, requests, goal lines.

Example of DR-10: Campus HR C01 sets VB-02 of TPL-TCH (20%) to 0% and gives its 20% to VB-01, or sets KRA-01 Teaching
Quality (30%) to 0% → "Trọng số KPI phải lớn hơn 0%" / "Trọng số KRA phải lớn hơn 0%", nothing is saved."""
from decimal import Decimal

import pytest
from conftest import login
from inc3_helpers import CHR, form_of, kra_of
from inc4_helpers import CAHR_C01, content_of, detail, propose
from inc4_helpers import form_of as campus_form
from inc5_helpers import reapply_2026
from sqlalchemy import func, select

from app.data.campus_tables import CampusRequest, CampusSnapshot
from app.data.goal_tables import GoalLine
from app.data.template_tables import CampusTemplate, TemplateKpiLine, TemplateKraLine, TemplateVersion
from app.scenarios.inc3_library import publish_2026
from app.scenarios.inc6_midyear import close_2026

KPI_0, KRA_0 = 'Trọng số KPI phải lớn hơn 0%', 'Trọng số KRA phải lớn hơn 0%'


@pytest.mark.ts('TS-19.1')
@pytest.mark.br('BR-02.1')
@pytest.mark.req('DR-10')
def test_a_template_refuses_a_kra_or_kpi_at_0_even_on_a_draft_save(client, db):
    h = login(client, CHR)
    d = client.get('/api/templates/TPL-DRAFT', headers=h).json()
    form = form_of(d)
    kra, kpi = kra_of(form, 'KRA-09'), kra_of(form, 'KRA-07')['kpis'][0]
    kra['kra_weight'], kpi['weight_in_kra'] = 0, 0
    r = client.put('/api/templates/TPL-DRAFT', json=form, headers=h)
    assert r.status_code == 409 and r.json()['code'] == 'BR-02.1'
    assert KRA_0 in r.json()['fields']['kra.KRA-09.kra_weight'] and KPI_0 in r.json()['fields'][f'kpi.{kpi["kpi_code"]}.weight_in_kra']
    assert client.get('/api/templates/TPL-DRAFT', headers=h).json()['revision'] == d['revision']      # nothing saved
    kra['kra_weight'], kpi['weight_in_kra'] = 0.01, 0.01                           # the smallest weight above 0 saves
    r = client.put('/api/templates/TPL-DRAFT', json=form, headers=h)
    assert r.status_code == 200, r.text
    new = {'template_name': 'Mẫu thử 0%', 'designation_codes': [], 'applicable_campus_codes': ['C01'],
           'kras': [{'kra_code': 'KRA-07', 'kra_weight': '0', 'kpis': [{'kpi_code': 'OPS-03', 'weight_in_kra': 100}]}]}
    r = client.post('/api/templates', json=new, headers=h)                         # a new template: same rule
    assert r.status_code == 409 and KRA_0 in r.json()['fields']['kra.KRA-07.kra_weight']


@pytest.mark.br('BR-02.1')
@pytest.mark.req('DR-10')
def test_a_campus_version_refuses_a_kra_or_kpi_at_0(client, db):
    publish_2026(db)
    h = login(client, CAHR_C01)
    d = detail(client, h, 'TPL-TCH')
    rev = d['campus']['revision']
    for change, field, msg in ((({'VB-02': '0', 'VB-01': '60'}), 'kpi.VB-02.weight_in_kra', KPI_0),   # KRA-09 still 100%
                               (({'KRA-01': '0', 'KRA-02': '65'}), 'kra.KRA-01.kra_weight', KRA_0)):  # KRA total still 100%
        for check in (True, False):                                                 # the check and the send
            r = propose(client, h, 'TPL-TCH', 'C01', campus_form(content_of(d), change), rev, check=check)
            assert r.status_code == 409 and msg in r.json()['fields'][field], r.text
    assert db.scalar(select(func.count()).select_from(CampusRequest)) == 0          # nothing saved (no draft)
    r = propose(client, h, 'TPL-TCH', 'C01', campus_form(content_of(d), {'VB-02': '0.01', 'VB-01': '59.99'}), rev, check=True)
    assert r.status_code == 200, r.text


def _weights(value) -> list[Decimal]:
    """Every kra_weight / weight_in_kra inside a stored content (any depth: kras, change lines, override lines)."""
    if isinstance(value, dict):
        own = [Decimal(str(value[k])) for k in ('kra_weight', 'weight_in_kra') if value.get(k) not in (None, '')]
        return own + [w for v in value.values() for w in _weights(v)]
    if isinstance(value, list):
        return [w for v in value for w in _weights(v)]
    return []


def _stored(db) -> list[Decimal]:
    out = []
    for col in (TemplateKraLine.kra_weight, TemplateKpiLine.weight_in_kra, GoalLine.kra_weight, GoalLine.weight_in_kra):
        out += list(db.scalars(select(col)))
    for rows in (select(TemplateVersion.content), select(CampusSnapshot.content), select(CampusRequest.proposal),
                 select(CampusRequest.change_lines), select(CampusTemplate.override_lines)):
        out += _weights(list(db.scalars(rows)))
    return out


@pytest.mark.req('DR-10')
@pytest.mark.parametrize('chain', [close_2026, reapply_2026], ids=['S-MYCLOSE2026', 'S-REAPPLY2026'])
def test_the_sample_data_has_no_kra_or_kpi_at_0(db, chain):
    assert all(w > 0 for w in _stored(db))                                         # seed L0 (2025 included)
    chain(db)
    got = _stored(db)
    assert len(got) > 1000 and all(w > 0 for w in got), sorted(got)[:5]
