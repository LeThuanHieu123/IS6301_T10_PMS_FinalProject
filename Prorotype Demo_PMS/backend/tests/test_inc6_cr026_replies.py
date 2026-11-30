"""INC-6 CR-026: trả lời nhiều tầng (BR-16.5): TS-09.2. A comment has up to three tiers of replies; a reply to a tier-3 reply
stays on tier 3 under the same parent and says whom it answers. Talk of EMP-039 (C02): L1 EMP-037, Campus HR C02 EMP-041."""
import datetime as dt

import pytest
from inc6_helpers import (
    CAHR_C02,
    EMP_039,
    L1_037,
    block,
    comment,
    find_comment,
    kpis,
    login,
    open_mid_year,
    reply,
    told,
    walk,
)
from sqlalchemy import select

from app.data.feedback_tables import Feedback

GS = 'GS-2026-039'


def _write(r) -> dict:
    """The block of a call that must have passed."""
    assert r.status_code == 200, r.text
    return r.json()


def _last(b: dict, kpi: str = 'ACA-01') -> dict:
    """The newest comment or reply of a KPI (by id)."""
    return max((x for c in kpis(b)[kpi]['comments'] for x in walk(c)), key=lambda x: x['id'])


@pytest.mark.ts('TS-09.2')
@pytest.mark.br('BR-16.5')
@pytest.mark.req('PM-20', 'VIS-1')
def test_ts09_2_replies_go_down_three_tiers_and_the_next_one_stays_on_tier_3(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    l1, emp, hr = login(client, L1_037), login(client, EMP_039), login(client, CAHR_C02)
    root = _last(_write(comment(client, l1, GS, 'Điểm dự giờ còn dưới chuẩn.', 'ACA-01')))
    t1 = _last(_write(reply(client, emp, GS, root['id'], 'Dạ em đã đăng ký dự giờ lại.')))
    t2 = _last(_write(reply(client, l1, GS, t1['id'], 'Thầy sẽ dự giờ ngày 20/06.')))
    t3 = _last(_write(reply(client, emp, GS, t2['id'], 'Dạ em cảm ơn thầy.')))
    t3b = _last(_write(reply(client, l1, GS, t3['id'], 'Thầy gửi biên bản sau buổi dự giờ.')))   # answers a tier-3 reply
    t3c = _last(_write(reply(client, hr, GS, t3b['id'], 'Campus HR ghi nhận.')))               # answers the tier-3 reply again
    b = block(client, emp, GS)
    top = kpis(b)['ACA-01']['comments'][0]
    assert [c['id'] for c in kpis(b)['ACA-01']['comments']] == [root['id']]
    assert [x['depth'] for x in walk(top)] == [0, 1, 2, 3, 3, 3]                                   # three tiers under the comment
    sub2 = top['replies'][0]['replies'][0]                                                         # the tier-2 reply
    assert [x['id'] for x in sub2['replies']] == [t3['id'], t3b['id'], t3c['id']]                  # the three tier-3 replies
    assert [x['reply_to_name'] for x in walk(top)] == [None, None, None, None, t3['author'], t3b['author']]
    assert find_comment(b, t3c['id'])['reply_to_name'] == find_comment(b, t3b['id'])['author']
    rows = {f.feedback_id: f for f in db.scalars(select(Feedback).where(Feedback.goal_sheet_id == GS, Feedback.phase == 'MY'))}
    assert [(rows[x].parent_id, rows[x].reply_to_id, rows[x].kpi_code) for x in (root['id'], t1['id'], t2['id'], t3['id'], t3b['id'], t3c['id'])] == [
        (None, None, 'ACA-01'), (root['id'], root['id'], 'ACA-01'), (t1['id'], t1['id'], 'ACA-01'), (t2['id'], t2['id'], 'ACA-01'),
        (t2['id'], t3['id'], 'ACA-01'), (t2['id'], t3b['id'], 'ACA-01')]                           # reply_to_id ≠ parent_id only on tier 3
    assert kpis(b)['ACA-01']['comment_count'] == 6 and b['counts']['comments'] == 6               # every reply is counted
    assert b['status'] == 'Goal Submitted'                                                          # BR-16.2 stays true


@pytest.mark.br('BR-16.5')
def test_a_reply_to_a_general_comment_stays_general_at_every_tier(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    l1, emp = login(client, L1_037), login(client, EMP_039)
    root = _write(comment(client, l1, GS, 'Nửa năm đầu em làm tốt.'))['comments'][-1]
    r1 = _write(reply(client, emp, GS, root['id'], 'Dạ.', kpi='ACA-02'))['comments'][0]['replies'][0]   # the KPI in the form is ignored
    r2 = _write(reply(client, l1, GS, r1['id'], 'Cố lên.'))['comments'][0]['replies'][0]['replies'][0]
    assert (r1['kpi_code'], r1['depth'], r2['kpi_code'], r2['depth']) == (None, 1, None, 2)
    assert kpis(block(client, emp, GS))['ACA-02']['comments'] == []


@pytest.mark.br('BR-16.5', 'BR-16.3')
@pytest.mark.req('PM-20')
def test_a_hr_who_replied_deep_is_part_of_the_talk(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    l1, emp, hr = login(client, L1_037), login(client, EMP_039), login(client, CAHR_C02)
    root = _last(_write(comment(client, l1, GS, 'Gốc.', 'ACA-01')))
    t1 = _last(_write(reply(client, emp, GS, root['id'], 'Một.')))
    t2 = _last(_write(reply(client, l1, GS, t1['id'], 'Hai.')))
    t3 = _last(_write(reply(client, emp, GS, t2['id'], 'Ba.')))
    before = len(told(db, 'MY_COMMENT_NEW'))
    _write(reply(client, hr, GS, t3['id'], 'Campus HR trả lời ở tầng 3.'))
    assert sorted(n.recipient_emp for n in told(db, 'MY_COMMENT_NEW')[before:]) == ['EMP-037', 'EMP-039']   # the writer is never told
    before = len(told(db, 'MY_COMMENT_NEW'))
    _write(comment(client, l1, GS, 'Thêm một ý nữa.', 'ACA-01'))
    assert sorted(n.recipient_emp for n in told(db, 'MY_COMMENT_NEW')[before:]) == ['EMP-039', 'EMP-041']   # BR-16.3: the HR replied


@pytest.mark.br('BR-16.5', 'BR-16.4')
@pytest.mark.req('PM-20')
def test_a_deep_reply_follows_the_rules_of_a_comment(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    l1, emp = login(client, L1_037), login(client, EMP_039)
    root = _last(_write(comment(client, l1, GS, 'Gốc.', 'ACA-01')))
    t1 = _last(_write(reply(client, emp, GS, root['id'], 'Một.')))
    other = _last(_write(comment(client, l1, 'GS-2026-038', 'Gốc của goal sheet khác.', 'ACA-01')))
    bad = reply(client, emp, GS, other['id'], 'Sai goal sheet.')
    assert bad.status_code == 409 and 'cùng goal sheet' in bad.json()['message']
    assert reply(client, emp, GS, t1['id'], 'x' * 1001).status_code == 409                          # up to 1.000 letters
    assert reply(client, emp, GS, t1['id'], '   ').status_code == 409                              # words or a file
    assert reply(client, emp, GS, 987654, 'Không có comment này.').status_code == 404
    assert reply(client, emp, GS, t1['id'], 'x' * 1000).status_code == 200
