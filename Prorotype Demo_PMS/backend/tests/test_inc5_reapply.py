"""INC-5 re-apply in the adjustment window (brief INC-05 AC-5, AC-10): TS-27.1, BR-39.4, BR-39.5, BR-15.2, BR-39.8, DR-08,
decision 0020 B4 (only the changed KPIs must be opened again), PM-14."""
import datetime as dt

import pytest
from conftest import login
from inc4_helpers import CAHR_C02, content_of, form_of, propose
from inc5_helpers import (
    CAHR_C01,
    CAHR_C03,
    CHR_011,
    detail,
    go,
    goals_2026,
    lines,
    nas_v2,
    reapply_2026,
    requests_2026,
    sheet,
    username,
)
from sqlalchemy import select

from app.data.campus_tables import CampusRequest
from app.data.system_tables import Notification
from app.services.access.hr_people import campus_hr, corporate_hr_for_campus

NAS_C01 = ['EMP-019', 'EMP-027', 'EMP-029', 'EMP-030', 'EMP-031', 'EMP-032', 'EMP-074', 'EMP-075']


def _told(db, code: str) -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    for n in db.scalars(select(Notification).where(Notification.event_code == code)):
        out.setdefault(n.link.rsplit('/', 1)[-1], set()).add(n.recipient_emp)
    return out


@pytest.mark.ts('TS-27.1')
@pytest.mark.br('BR-39.4', 'BR-39.5', 'BR-15.2')
@pytest.mark.req('DR-08', 'PM-14', 'TR-goal_sheet.reapply_template>assigned')
def test_ts27_1_nas_v2_reapplied_to_the_8_goal_sheets_of_c01(client, db):
    goals_2026(db)
    go(db, dt.date(2026, 3, 10))
    nas_v2(db)
    go(db, dt.date(2026, 3, 15))
    h = login(client, CAHR_C01)
    c = client.get('/api/templates/TPL-NAS', headers=h).json()['campus']
    chk = client.post('/api/templates/TPL-NAS/campus/C01/apply', json={'mode': 'follow', 'revision': c['revision'], 'check': True},
                      headers=h).json()
    assert chk['resubmit'] == {'count': 8, 'due': '2026-03-22',
                               'text': '8 nhân viên đang có goal sheet TPL-NAS ở C01 sẽ phải Submit lại, hạn 22/03/2026 (BR-39.5)'}
    before = {e: sheet(db, e).status for e in NAS_C01}
    assert before['EMP-031'] == 'Assigned' and before['EMP-019'] == 'Goal Submitted'     # people who submitted and who did not
    assert client.post('/api/templates/TPL-NAS/campus/C01/apply', json={'mode': 'follow', 'revision': c['revision']},
                       headers=h).status_code == 200
    for e in NAS_C01:
        gs = sheet(db, e)
        assert (gs.status, gs.reapplied_at, gs.resubmit_due) == ('Assigned', dt.date(2026, 3, 15), dt.date(2026, 3, 22)), e
        assert gs.source_version == 'TPL-NAS v2 (C01, Applied)' and gs.goal_submitted_at is None
    got = lines(db, sheet(db, 'EMP-019'))
    assert got['OPS-01'].rubric_viewed_at is None and all(x.rubric_viewed_at for k, x in got.items() if k != 'OPS-01')
    told = _told(db, 'GOAL_REAPPLIED')
    gs19 = sheet(db, 'EMP-019')
    assert told[gs19.goal_sheet_id] == {'EMP-019', 'EMP-017'}                             # DR-08: the employee and his L1
    assert len([k for k in told if k.startswith('GS-2026')]) == 8
    assert sheet(db, 'EMP-019', 2025).status == 'MY Completed'                             # other cycles never move (2025: seed L4)
    d = detail(client, login(client, 'tram.ln.032@growthgroup.demo'), sheet(db, 'EMP-032').goal_sheet_id)
    ops = next(p for k in d['kras'] for p in k['kpis'] if p['kpi_code'] == 'OPS-01')
    assert ops['change']['kinds'] == ['Rubric'] and ops['change']['old']['rubric'][4]['description'] != ops['rubric'][4]['description']
    assert d['changed_count'] == 1 and d['due'] == '2026-03-22'


@pytest.mark.br('BR-15.2')
def test_resubmit_after_opening_only_the_changed_rubric(client, db):
    reapply_2026(db)
    gs = sheet(db, 'EMP-019')
    me = login(client, username(db, 'EMP-019'))
    d = detail(client, me, gs.goal_sheet_id)
    assert d['blocked']['submit'] == 'Mở rubric của 1 KPI còn lại trước khi Submit: OPS-01'
    assert client.post(f'/api/goal-sheets/{gs.goal_sheet_id}/rubric-viewed', json={'kpi_code': 'OPS-01'}, headers=me).json()['can_submit']
    ok = client.post(f'/api/goal-sheets/{gs.goal_sheet_id}/submit', json={'revision': d['revision']}, headers=me)
    assert ok.status_code == 200 and ok.json()['status'] == 'Goal Submitted'


@pytest.mark.br('BR-39.8')
def test_resubmit_overdue_reminders(client, db):
    """8.4 RESUBMIT_OVERDUE: 1 and 3 days after the hạn Submit lại 22/03 -> 23/03, 25/03; employee + Campus HR of C01;
    for a goal sheet of a Campus HR (EMP-027), Corporate HR instead (DR-29)."""
    reapply_2026(db)
    go(db, dt.date(2026, 3, 26))
    sent = db.scalars(select(Notification).where(Notification.event_code == 'RESUBMIT_OVERDUE')).all()
    assert {n.biz_date for n in sent} == {dt.date(2026, 3, 23), dt.date(2026, 3, 25)}
    by_sheet = _told(db, 'RESUBMIT_OVERDUE')
    assert by_sheet[sheet(db, 'EMP-031').goal_sheet_id] == {'EMP-031', *campus_hr(db, 'C01')}
    assert by_sheet[sheet(db, 'EMP-027').goal_sheet_id] == {'EMP-027', *corporate_hr_for_campus(db, 'C01')}


@pytest.mark.br('BR-39.5', 'BR-39.4')
def test_reapply_comes_with_the_apply_of_the_approved_version(client, db):
    """v19 (decision 0022 B2): REQ-005 (C03 adds ACA-05 to TPL-TCH): sending and approving change no goal sheet (no
    resubmit line in those boxes); the Apply box of the Campus HR of C03 says EMP-048 (Teacher C03) must submit again,
    and pressing Apply bản đã duyệt re-applies it."""
    requests_2026(db)
    h2 = login(client, CAHR_C02)
    t = client.get('/api/templates/TPL-NAS', headers=h2).json()
    chk = propose(client, h2, 'TPL-NAS', 'C02', form_of(content_of(t), {'OPS-01': '50', 'OPS-02': '20'}), t['campus']['revision'],
                  check=True).json()
    assert chk['resubmit'] is None
    r = db.scalar(select(CampusRequest).where(CampusRequest.status == 'Waiting Approval'))
    chr_ = login(client, CHR_011)
    assert client.get(f'/api/campus-requests/{r.req_code}', headers=chr_).json()['resubmit'] is None
    assert client.post(f'/api/campus-requests/{r.req_code}/approve', json={}, headers=chr_).status_code == 200
    gs = sheet(db, 'EMP-048')
    assert gs.status == 'Goal Submitted' and 'ACA-05' not in lines(db, gs)
    c03 = login(client, CAHR_C03)
    c = client.get('/api/templates/TPL-TCH', headers=c03).json()['campus']
    assert c['status'] == 'Approved'
    body = {'mode': 'approved', 'revision': c['revision']}
    box = client.post('/api/templates/TPL-TCH/campus/C03/apply', json={**body, 'check': True}, headers=c03).json()
    assert box['resubmit']['count'] == 1 and box['resubmit']['due'] == '2026-04-27'
    assert client.post('/api/templates/TPL-TCH/campus/C03/apply', json=body, headers=c03).status_code == 200
    gs = sheet(db, 'EMP-048')
    assert gs.status == 'Assigned' and gs.resubmit_due == dt.date(2026, 4, 27) and 'ACA-05' in lines(db, gs)
