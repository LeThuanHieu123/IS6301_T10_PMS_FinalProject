"""G4.5 review fixes of INC-5 (docs/reviews/G4_5_report.md, decision 0021): F1 deleting a Revoked template (history of
Submit, goal sheets to Exception), F2 a new bản with the same goals, F3 relation of Corporate HR, F4 the Exception note,
F6 the 31/07 cap of BR-13.2 and a locked account at Apply."""
import datetime as dt

import pytest
from conftest import login
from inc3_helpers import form_of, three_kpi_template
from inc4_helpers import apply, campus
from inc5_helpers import (
    CAHR_C01,
    CAHR_C03,
    CHR_004,
    CHR_007,
    apply_all_new,
    detail,
    go,
    goals_2026,
    lines,
    listing,
    redesignate,
    sheet,
    username,
    view_all,
)
from sqlalchemy import func, select

from app.data.system_tables import Notification
from app.scenarios.inc3_library import publish_2026
from app.services.access.hr_people import campus_hr, corporate_hr_for_campus


def _told(db, code: str) -> list[Notification]:
    return list(db.scalars(select(Notification).where(Notification.event_code == code).order_by(Notification.id)))


def _row(client, h, emp: str) -> dict:
    return next(r for r in listing(client, h)['rows'] if r['emp_code'] == emp)


def _fac_template(client, db) -> tuple[str, dict, dict]:
    """Decision 0021 B1 example: DES-FAC leaves TPL-NAS for a new template used only at C01; C01 Applies it at 2.2 and
    gives goals on 15/01/2026, so EMP-031 (DES-FAC, C01) is Assigned from it and nobody else uses it."""
    publish_2026(db)
    go(db, dt.date(2026, 1, 14))
    chr_ = login(client, CHR_004)
    redesignate(client, chr_, 'TPL-NAS', remove=('DES-FAC',))
    t = client.post('/api/templates', json=three_kpi_template(applicable_campus_codes=['C01']), headers=chr_)
    assert t.status_code == 200, t.text
    code = t.json()['template_code']
    p = client.post(f'/api/templates/{code}/publish', json={'revision': t.json()['revision']}, headers=chr_)
    assert p.status_code == 200, p.text
    hr = login(client, CAHR_C01)
    assert apply(client, hr, code, 'C01', 'follow', campus(client, hr, code)['revision']).status_code == 200   # gives goals
    gs = sheet(db, 'EMP-031')
    assert (gs.status, gs.template_code) == ('Assigned', code)
    return code, chr_, hr


def _revoke(client, h, code: str) -> dict:
    d = client.get(f'/api/templates/{code}', headers=h).json()
    r = client.post(f'/api/templates/{code}/revoke', json={'revision': d['revision'], 'reason': 'Gộp lại vào TPL-NAS'}, headers=h)
    assert r.status_code == 200, r.text
    return client.get(f'/api/templates/{code}', headers=h).json()


@pytest.mark.br('BR-38.8', 'BR-14.2')
@pytest.mark.req('TR-goal_sheet.delete_template>exception')
def test_g45_f1_delete_revoked_template_sends_its_goal_sheets_to_exception(client, db):
    code, chr_, hr = _fac_template(client, db)
    d = _revoke(client, chr_, code)
    assert 'delete' in d['allowed_actions'] and not d['has_submitted_goal']
    assert d['delete_note'].startswith(f'1 goal sheet đang Assigned (chưa ai Submit) được giao từ {code} sẽ về Exception')
    told_before = len(_told(db, 'NO_TEMPLATE'))
    r = client.delete(f'/api/templates/{code}', params={'revision': d['revision']}, headers=chr_)
    assert r.status_code < 300, r.text
    db.expire_all()
    gs = sheet(db, 'EMP-031')
    assert (gs.status, gs.exception_reason, gs.template_code, gs.source_version, gs.goal_due) == ('Exception', 'no_template', None, None, None)
    assert lines(db, gs) == {}
    row = _row(client, hr, 'EMP-031')
    assert row['assign_result'] == 'Chưa có template' and row['exception_note'].startswith('Chưa có template cho')
    last = client.get(f'/api/goal-sheets/{gs.goal_sheet_id}/history', headers=hr).json()[-1]
    assert (last['event'], last['from_status'], last['to_status']) == ('Template bị xóa', 'Assigned', 'Exception')
    new = _told(db, 'NO_TEMPLATE')[told_before:]
    assert sorted(n.recipient_emp for n in new) == sorted(set(corporate_hr_for_campus(db, 'C01')) | set(campus_hr(db, 'C01')))
    redesignate(client, chr_, 'TPL-NAS', add=('DES-FAC',))              # a template fits again: C01 presses Apply on it
    assert apply(client, hr, 'TPL-NAS', 'C01', 'follow', campus(client, hr, 'TPL-NAS')['revision']).status_code == 200
    db.expire_all()
    assert (sheet(db, 'EMP-031').status, sheet(db, 'EMP-031').template_code) == ('Assigned', 'TPL-NAS')


@pytest.mark.br('BR-38.8')
def test_g45_f1_submitted_then_reapplied_still_blocks_delete(client, db):
    """TS-24.2 after a re-apply: EMP-031 submitted, the goals changed, C01 followed -> Assigned again, but it was
    submitted, so the Revoked template cannot be deleted (no server error either)."""
    code, chr_, hr = _fac_template(client, db)
    go(db, dt.date(2026, 2, 2))
    me = login(client, username(db, 'EMP-031'))
    view_all(client, me, detail(client, me, 'GS-2026-031'))
    s = client.post('/api/goal-sheets/GS-2026-031/submit', json={'revision': detail(client, me, 'GS-2026-031')['revision']}, headers=me)
    assert s.status_code == 200, s.text
    d = _revoke(client, chr_, code)
    kras = [{'kra_code': 'KRA-07', 'kra_weight': 90, 'kpis': [{'kpi_code': 'OPS-01', 'weight_in_kra': 50},
                                                                {'kpi_code': 'OPS-03', 'weight_in_kra': 50}]},
            {'kra_code': 'KRA-09', 'kra_weight': 10, 'kpis': [{'kpi_code': 'VB-01', 'weight_in_kra': 100}]}]
    d = client.put(f'/api/templates/{code}', json=form_of(d, kras=kras), headers=chr_).json()
    assert client.post(f'/api/templates/{code}/publish', json={'revision': d['revision']}, headers=chr_).status_code == 200
    assert apply(client, hr, code, 'C01', 'follow', campus(client, hr, code)['revision']).status_code == 200
    db.expire_all()
    gs = sheet(db, 'EMP-031')
    assert (gs.status, gs.goal_submitted_at) == ('Assigned', None)                  # re-applied (BR-39.4)
    d = _revoke(client, chr_, code)
    assert d['has_submitted_goal'] and 'delete' not in d['allowed_actions'] and d['delete_note'] is None
    r = client.delete(f'/api/templates/{code}', params={'revision': d['revision']}, headers=chr_)
    assert 400 <= r.status_code < 500 and 'BR-38.7' in r.text


@pytest.mark.br('BR-39.4', 'BR-39.5')
def test_g45_f2_new_version_with_the_same_goals_needs_no_resubmit(client, db):
    goals_2026(db)
    go(db, dt.date(2026, 3, 10))
    redesignate(client, login(client, CHR_004), 'TPL-TCH', add=('DES-SRT',))  # v2 only adds a designation
    hr = login(client, CAHR_C01)
    before = {e: (sheet(db, e).status, sheet(db, e).goal_submitted_at, {k for k, x in lines(db, sheet(db, e)).items() if x.rubric_viewed_at})
              for e in ('EMP-022', 'EMP-026')}
    reapplied = db.scalar(select(func.count()).select_from(Notification).where(Notification.event_code == 'GOAL_REAPPLIED'))
    rev = campus(client, hr, 'TPL-TCH')['revision']
    chk = client.post('/api/templates/TPL-TCH/campus/C01/apply', json={'mode': 'follow', 'revision': rev, 'check': True}, headers=hr)
    assert chk.json()['resubmit'] == {'count': 0, 'due': None, 'text': '2 goal sheet TPL-TCH ở C01 chỉ ghi bản mới: mục tiêu không '
                                                                         'đổi, không ai phải Submit lại (decision 0021 B2)'}
    assert apply(client, hr, 'TPL-TCH', 'C01', 'follow', rev).status_code == 200
    db.expire_all()
    for e, (status, submitted, viewed) in before.items():
        gs = sheet(db, e)
        assert (gs.status, gs.goal_submitted_at, gs.reapplied_at) == (status, submitted, None)
        assert gs.source_version.startswith('TPL-TCH v2 (C01') and viewed == {k for k, x in lines(db, gs).items() if x.rubric_viewed_at}
        last = client.get(f'/api/goal-sheets/{gs.goal_sheet_id}/history', headers=hr).json()[-1]
        assert last['event'] == 'Ghi bản mới (mục tiêu không đổi)'
    assert db.scalar(select(func.count()).select_from(Notification).where(Notification.event_code == 'GOAL_REAPPLIED')) == reapplied
    assert before['EMP-026'][0] == 'Goal Submitted'


@pytest.mark.req('DR-36')
def test_g45_f3_corporate_hr_reads_every_row_as_all_campuses(client, db):
    goals_2026(db)
    out = listing(client, login(client, CHR_004))
    assert out['relations'] == ['Mọi campus'] and len(out['rows']) == 43               # v20 (DR-52): 43 people
    assert listing(client, login(client, CAHR_C01))['relations'] == ['Campus mình', 'Của tôi']


@pytest.mark.br('BR-14.1')
def test_g45_f4_exception_note_follows_its_label(client, db):
    publish_2026(db)
    chr_ = login(client, CHR_004)
    redesignate(client, chr_, 'TPL-TCH', add=('DES-SRT',))
    go(db, dt.date(2026, 1, 14))
    hr = login(client, CAHR_C03)
    apply_all_new(client, hr, 'C03')
    redesignate(client, chr_, 'TPL-TCH', remove=('DES-SRT',))           # no longer two templates before anyone picked
    row = _row(client, hr, 'EMP-047')
    assert row['assign_result'] == 'Trùng template'
    assert row['exception_note'].startswith('Nay chỉ còn TPL-SRT dùng được cho') and 'giao lại thủ công' in row['exception_note']
    d = detail(client, hr, row['goal_sheet_id'])
    assert d['exception_note'] == row['exception_note'] and [c['template_code'] for c in d['choices']] == ['TPL-SRT']
    assert apply(client, hr, 'TPL-TCH', 'C03', 'follow', campus(client, hr, 'TPL-TCH')['revision']).status_code == 200
    db.expire_all()
    assert (sheet(db, 'EMP-047').status, sheet(db, 'EMP-047').template_code) == ('Assigned', 'TPL-SRT')


@pytest.mark.br('BR-13.2')
def test_g45_f6_joiner_on_28_07_is_reminded_by_31_07(client, db):
    goals_2026(db)
    go(db, dt.date(2026, 7, 28))
    hr = login(client, CHR_007)
    assert client.post('/api/demo/hrms/changesets/teacher-a-c03', headers=hr).status_code == 200
    r = client.post('/api/accounts', json={'emp_code': 'EMP-080', 'manual_roles': [], 'campuses': []}, headers=hr)
    assert r.status_code == 200, r.text
    assert sheet(db, 'EMP-080').goal_due == dt.date(2026, 7, 31)          # 28/07 + 7 days would be 04/08


@pytest.mark.br('BR-13.1')
@pytest.mark.req('TR-goal_sheet.becomes_eligible>assigned')
def test_g45_f6_locked_account_gets_goals_after_unlock(client, db):
    publish_2026(db)
    chr_ = login(client, CHR_007)
    user = username(db, 'EMP-026')
    assert client.post(f'/api/accounts/{user}/lock', headers=chr_).status_code == 200
    go(db, dt.date(2026, 1, 14))
    hr = login(client, CAHR_C01)
    apply_all_new(client, hr, 'C01')
    assert sheet(db, 'EMP-026') is None and sheet(db, 'EMP-022') is not None
    assert client.post(f'/api/accounts/{user}/unlock', headers=chr_).status_code == 200   # v19: given at once (becomes_eligible)
    db.expire_all()
    assert (sheet(db, 'EMP-026').status, sheet(db, 'EMP-026').template_code) == ('Assigned', 'TPL-TCH')


@pytest.mark.br('BR-38.8')
def test_g45_draft_template_with_2025_goals_cannot_be_deleted(client, db):
    """Seed 01/01/2026: TPL-TCH is still Draft (published by S-TPL2026) but the 2025 goal sheets were given from it; deleting
    it would wipe that history, so it is blocked like a Revoked template with submitted goals."""
    chr_ = login(client, CHR_004)
    d = client.get('/api/templates/TPL-TCH', headers=chr_).json()
    assert d['status'] == 'Draft' and d['has_submitted_goal'] and 'delete' not in d['allowed_actions']
    assert 'BR-38.8' in d['blocked']['delete']
    r = client.delete('/api/templates/TPL-TCH', params={'revision': d['revision']}, headers=chr_)
    assert 400 <= r.status_code < 500 and 'BR-38.8' in r.text
    assert sheet(db, 'EMP-022', 2025).template_code == 'TPL-TCH'
