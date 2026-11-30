"""INC-6 CR-025: cảm xúc trên comment và trả lời (BR-16.6): TS-09.3, BR-16.4 (window), PM-20, VIS-1.
Five kinds (like, love, clap, wow, sad), one per person per comment, no notification, no revision, not counted."""
import datetime as dt

import pytest
from inc6_helpers import (
    CAHR_C01,
    CAHR_C02,
    EMP_039,
    L1_037,
    block,
    comment,
    find_comment,
    go,
    kpis,
    login,
    open_mid_year,
    react,
    reply,
)
from sqlalchemy import func, select

from app.data.feedback_tables import Feedback
from app.data.org_tables import Employee
from app.data.system_tables import Notification

GS = 'GS-2026-039'
KINDS = ['like', 'love', 'clap', 'wow', 'sad']


def _counts(**n: int) -> dict[str, int]:
    return {k: n.get(k, 0) for k in KINDS}


def _notifications(db) -> tuple[int, int]:
    """(how many, last id): a new notification of any type changes it."""
    return db.scalar(select(func.count()).select_from(Notification)), db.scalar(select(func.max(Notification.id))) or 0


def _name(db, emp_code: str) -> str:
    return db.get(Employee, emp_code).full_name


def _talk(client, emp, l1) -> tuple[int, int]:
    """EMP-039 writes a comment on ACA-01, L1 EMP-037 replies; returns (comment id, reply id)."""
    r = comment(client, emp, GS, 'Dạ em đã đăng ký dự giờ lại tháng 6.', 'ACA-01')
    assert r.status_code == 200, r.text
    root = kpis(r.json())['ACA-01']['comments'][-1]['id']
    r = reply(client, l1, GS, root, 'Thầy ghi nhận.')
    assert r.status_code == 200, r.text
    return root, kpis(r.json())['ACA-01']['comments'][-1]['replies'][-1]['id']


@pytest.mark.ts('TS-09.3')
@pytest.mark.br('BR-16.6', 'BR-16.4')
@pytest.mark.req('PM-20', 'VIS-1')
def test_ts09_3_campus_hr_changes_a_reaction_and_the_window_closes(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    emp, l1, hr = login(client, EMP_039), login(client, L1_037), login(client, CAHR_C02)
    root, _ = _talk(client, emp, l1)
    sent = _notifications(db)
    r = react(client, hr, root, 'like')
    assert r.status_code == 200, r.text
    shown = find_comment(r.json(), root)['reactions']
    assert shown == {'counts': _counts(like=1), 'mine': 'like', 'people': [{'name': _name(db, 'EMP-041'), 'reaction': 'like'}]}
    shown = find_comment(react(client, hr, root, 'clap').json(), root)['reactions']      # change, not add
    assert shown == {'counts': _counts(clap=1), 'mine': 'clap', 'people': [{'name': _name(db, 'EMP-041'), 'reaction': 'clap'}]}
    own = find_comment(react(client, emp, root, 'love').json(), root)['reactions']         # also on his own comment
    assert own['counts'] == _counts(love=1, clap=1) and own['mine'] == 'love'
    assert [(p['name'], p['reaction']) for p in own['people']] == [(_name(db, 'EMP-041'), 'clap'), (_name(db, 'EMP-039'), 'love')]
    assert find_comment(block(client, hr, GS), root)['reactions']['mine'] == 'clap'      # `mine` is the viewer's own
    assert _notifications(db) == sent                                                    # no notification at all
    go(db, dt.date(2026, 10, 1))
    late = react(client, l1, root, 'wow')
    assert late.status_code == 409 and late.json()['code'] == 'BR-16.4'
    after = block(client, l1, GS)
    assert find_comment(after, root)['reactions']['counts'] == _counts(love=1, clap=1)   # history stays, read only
    assert react(client, hr, root, None).status_code == 409                              # taking back is closed too


@pytest.mark.br('BR-16.6')
@pytest.mark.req('PM-20')
def test_one_reaction_each_taken_back_and_never_counted_as_a_comment(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    emp, l1, hr = login(client, EMP_039), login(client, L1_037), login(client, CAHR_C02)
    root, rep = _talk(client, emp, l1)
    before = block(client, emp, GS)
    sent = _notifications(db)
    for kind in KINDS:                                                                   # each of the five works, on a reply too
        got = find_comment(react(client, l1, rep, kind).json(), rep)['reactions']
        assert got['mine'] == kind and sum(got['counts'].values()) == 1 and got['counts'][kind] == 1
    gone = find_comment(react(client, l1, rep, None).json(), rep)['reactions']           # same kind again = the page sends null
    assert gone == {'counts': _counts(), 'mine': None, 'people': []}
    assert react(client, l1, rep, None).status_code == 200                               # nothing to take back: still fine
    react(client, hr, root, 'wow')
    after = block(client, emp, GS)
    assert after['revision'] == before['revision']                                       # BR-16.6: no new revision
    assert after['counts']['comments'] == before['counts']['comments'] == 2
    assert after['status'] == before['status'] and _notifications(db) == sent
    n = len(list(db.scalars(select(Feedback).where(Feedback.goal_sheet_id == GS))))
    assert n == 2                                                                        # a reaction is not a comment row
    comment(client, l1, GS, 'Một comment mới.', 'ACA-01')                                # the HR only reacted: not in the talk
    assert sorted(x.recipient_emp for x in db.scalars(select(Notification).where(Notification.id > sent[1]))) == ['EMP-039']


@pytest.mark.br('BR-16.6')
@pytest.mark.req('PM-20')
def test_reaction_guards(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    emp, l1, stranger = login(client, EMP_039), login(client, L1_037), login(client, CAHR_C01)
    root, _ = _talk(client, emp, l1)
    assert react(client, stranger, root, 'like').status_code == 403                      # C01 Campus HR cannot see a C02 sheet
    assert client.put(f'/api/comments/{root}/reaction', json={'reaction': 'like'}).status_code == 401
    bad = react(client, emp, root, 'haha')
    assert bad.status_code == 409 and bad.json()['code'] == 'VALIDATION'                 # only the five kinds
    assert react(client, emp, 987654, 'like').status_code == 404
    note = Feedback(goal_sheet_id=GS, kpi_code='ACA-01', phase='MY-SELF', from_emp_code='EMP-039', from_role='Employee',
                    content='Nhận xét khi chọn khác mức gợi ý', created_at=dt.datetime.now(dt.UTC))
    db.add(note)
    db.flush()
    assert react(client, emp, note.feedback_id, 'like').status_code == 404               # a nhận xét is not a comment
    assert find_comment(block(client, emp, GS), root)['reactions']['counts'] == _counts()
