"""CR-020 after review CR020_1 (decision 0023), the part of menu 2.2: the first Apply of a template at a campus is allowed
past the lock date until the Mid-Year close (BR-39.11), a re-Apply is not (BR-39.6); publish / revoke when a campus runs two
cycles (F4 b); a database of docs v18 upgraded by migration g0200a1b2c3d (F2, F4 c)."""
import datetime as dt

import pytest
from alembic import command
from alembic.config import Config
from conftest import login
from inc4_helpers import CAHR_C02, CHR_007
from inc5_helpers import CAHR_C03, CAHR_C05, CHR_004, apply_template, go, people_of, redesignate, sheet
from sqlalchemy import select, text

from app.core.config import BACKEND_DIR
from app.data.config_tables import AppraisalCycle
from app.data.template_tables import CampusTemplate
from app.scenarios.inc3_library import publish_2026
from app.scenarios.inc4_campus import campus_2026


def _campus(client, h, code: str, cycle: str | None = None) -> dict:
    r = client.get(f'/api/templates/{code}' + (f'?cycle={cycle}' if cycle else ''), headers=h)
    assert r.status_code == 200, r.text
    return r.json()['campus']


def _apply_all_but(client, h, org: str, skip: str) -> None:
    for t in client.get('/api/templates', headers=h).json()['rows']:
        if t['status'] == 'New' and t['template_code'] != skip:
            assert apply_template(client, h, t['template_code'], org).status_code == 200


@pytest.mark.br('BR-39.11', 'BR-39.6')
def test_first_apply_is_allowed_after_the_lock_date_until_the_mid_year_close(client, db):
    """C03 forgot TPL-NAS: on 10/05 (lock date 02/05) the first Apply still works and its people get goals (hạn 17/05); TPL-TCH,
    Applied since 14/01, gets v2 after the lock date and cannot be Applied again. C05 never Applied TPL-NAS: on 01/08 it can't."""
    publish_2026(db)
    go(db, dt.date(2026, 1, 14))
    c03 = login(client, CAHR_C03)
    _apply_all_but(client, c03, 'C03', 'TPL-NAS')
    go(db, dt.date(2026, 5, 10))
    c03 = login(client, CAHR_C03)
    nas = _campus(client, c03, 'TPL-NAS')
    assert nas['lock_date'] == '2026-05-02' and 'apply' in nas['allowed_actions']
    assert apply_template(client, c03, 'TPL-NAS', 'C03').status_code == 200
    assert {(sheet(db, e).status, sheet(db, e).goal_due) for e in people_of(db, 'C03', 'TPL-NAS')} == {('Assigned', dt.date(2026, 5, 17))}
    redesignate(client, login(client, CHR_004), 'TPL-TCH', add=('DES-SRT',))         # v2 after the lock date: C03 New again
    tch = _campus(client, login(client, CAHR_C03), 'TPL-TCH')
    assert tch['status'] == 'New' and tch['has_current'] and 'apply' not in tch['allowed_actions']
    assert 'BR-39.6' in tch['blocked']['apply']
    go(db, dt.date(2026, 8, 1))
    late = _campus(client, login(client, CAHR_C05), 'TPL-NAS')
    assert 'apply' not in late['allowed_actions'] and 'DR-24' in late['blocked']['apply']


@pytest.mark.br('BR-40.3', 'BR-41.4')
@pytest.mark.req('TR-campus_template.revoke_template>revoked', 'TR-campus_template.publish_template>new<revoked')
def test_publish_and_revoke_when_a_campus_runs_two_cycles(client, db):
    """TS-40 data: C02 runs CYC-2026 and CYC-2027. Revoke touches both running cycles; the publish of v2 (COM-01 changed)
    makes only the newest running cycle New (with the change icon); 2026 stays Revoked with its bản đang dùng (decision 0022 B2)."""
    campus_2026(db)
    go(db, dt.date(2026, 4, 25))
    assert client.post('/api/policies/POL-2027/toggle', json={'active': True}, headers=login(client, CHR_007)).status_code == 200
    h = login(client, CAHR_C02)
    src = db.scalar(select(AppraisalCycle).where(AppraisalCycle.cycle_code == 'CYC-2026', AppraisalCycle.org_code == 'C02'))
    new = client.post('/api/cycles', json=client.get(f'/api/cycles/{src.id}/clone-preview?year=2027', headers=h).json(), headers=h).json()
    assert client.post(f'/api/cycles/{new["id"]}/activate', headers=h).status_code == 200
    chr_ = login(client, CHR_004)
    d = client.get('/api/templates/TPL-TCH', headers=chr_).json()
    assert client.post('/api/templates/TPL-TCH/revoke', json={'revision': d['revision'], 'reason': 'Sửa COM-01'}, headers=chr_).status_code == 200
    rows = {db.get(AppraisalCycle, r.cycle_id).cycle_code: r for r in db.scalars(select(CampusTemplate).where(
        CampusTemplate.template_code == 'TPL-TCH', CampusTemplate.org_code == 'C02'))}
    assert {k: r.status for k, r in rows.items()} == {'CYC-2026': 'Revoked', 'CYC-2027': 'Revoked'}
    d = client.get('/api/templates/TPL-TCH', headers=chr_).json()
    p = next(p for k in d['kras'] for p in k['kpis'] if p['kpi_code'] == 'COM-01')
    lv = [{'level_code': x['level_code'], 'enabled': x['enabled'] == 'Y', 'range_from': x['range_from'],
           'description': x['description'] + (' (v2)' if x['level_code'] == '1A' else '')} for x in p['rubric']]
    d = client.put('/api/templates/TPL-TCH/rubrics/COM-01', json={'revision': d['revision'], 'levels': lv}, headers=chr_)
    assert d.status_code == 200, d.text
    assert client.post('/api/templates/TPL-TCH/publish', json={'revision': d.json()['revision']}, headers=chr_).status_code == 200
    db.expire_all()
    assert (rows['CYC-2027'].status, rows['CYC-2026'].status) == ('New', 'Revoked')
    assert rows['CYC-2026'].current_snapshot_id is not None
    c = _campus(client, login(client, CAHR_C02), 'TPL-TCH')
    assert c['cycle_code'] == 'CYC-2027' and any('COM-01' in x['item'] for x in c['changes'])


def test_upgrade_of_a_v18_database_turns_approved_into_applied(db):
    """Review CR020_1 F2: in v18 an approved request set the bản đang dùng at once (Approved = in use with a part); in v19
    Approved waits for Apply. Upgrading a v18 database (downgrade to f0500a1b2c3d, put the v18 status back, upgrade) gives
    Applied rows and goal sheets "(C02, Applied)", rows in CYC-2026 and 23 notification types (decision 0023 B2; v29 BR-41.7, BR-41.8)."""
    campus_2026(db)
    db.flush()
    conn = db.connection()
    cfg = Config()
    cfg.set_main_option('script_location', str(BACKEND_DIR / 'alembic'))
    cfg.attributes['connection'] = conn                       # inside the test transaction: rolled back afterwards
    command.downgrade(cfg, 'f0500a1b2c3d')
    pairs = "(('TPL-TCH', 'C02'), ('TPL-AST', 'C04'))"
    conn.execute(text(f"UPDATE campus_template SET status = 'Approved' WHERE (template_code, org_code) IN {pairs}"))
    conn.execute(text("UPDATE goal_sheet SET source_version = replace(source_version, ', Applied)', ', Approved)') "
                      f"WHERE (template_code, calibration_pool) IN {pairs}"))
    assert conn.scalar(text("SELECT count(*) FROM goal_sheet WHERE source_version LIKE '%Approved)'")) > 0
    command.upgrade(cfg, 'head')
    got = conn.execute(text("SELECT t.status, c.cycle_code FROM campus_template t JOIN appraisal_cycle c ON c.id = t.cycle_id "
                            f"WHERE (t.template_code, t.org_code) IN {pairs}")).all()
    assert sorted(got) == [('Applied', 'CYC-2026'), ('Applied', 'CYC-2026')]
    assert conn.scalar(text("SELECT count(*) FROM goal_sheet WHERE source_version LIKE '%Approved)'")) == 0
    assert conn.scalar(text("SELECT count(*) FROM notification_setting")) == 23
    db.expire_all()
