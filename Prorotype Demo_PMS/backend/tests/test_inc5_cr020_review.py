"""CR-020 after review CR020_1 (decision 0023), the goals: Nhắc Apply template and the notice of 2.2 while people wait for a
template to be Applied (TS-41.1, BR-39.12), "Không được giao" after the Mid-Year close (F1), NO_TEMPLATE of a Campus HR's
goal sheet to Corporate HR only (F3), Giao lại template on several rows refused as a whole (F4 a)."""
import datetime as dt

import pytest
from conftest import login
from inc5_helpers import (
    CAHR_C03,
    CAHR_C05,
    CHR_004,
    apply_template,
    go,
    listing,
    people_of,
    redesignate,
    sheet,
    told,
)

from app.scenarios.inc3_library import publish_2026
from app.services.access.hr_people import campus_hr, corporate_hr_for_campus

JAN14 = dt.date(2026, 1, 14)


def _apply_all_but(client, h, org: str, skip: str) -> None:
    for t in client.get('/api/templates', headers=h).json()['rows']:
        if t['status'] == 'New' and t['template_code'] != skip:
            assert apply_template(client, h, t['template_code'], org).status_code == 200


@pytest.mark.ts('TS-41.1')
@pytest.mark.br('BR-39.12', 'BR-13.2')
def test_ts41_1_reminder_then_first_apply_after_the_lock_date(client, db):
    publish_2026(db)
    go(db, JAN14)
    _apply_all_but(client, login(client, CAHR_C03), 'C03', 'TPL-NAS')
    nas = people_of(db, 'C03', 'TPL-NAS')
    assert len(nas) == 2 and all(sheet(db, e) is None for e in nas)
    go(db, dt.date(2026, 2, 25))
    c03 = login(client, CAHR_C03)
    assert client.get('/api/templates', headers=c03).json()['waiting'] == [{'template_code': 'TPL-NAS', 'count': 2}]
    assert client.get('/api/templates', headers=login(client, CHR_004)).json()['waiting'] == []
    go(db, dt.date(2026, 5, 10))
    sent = [n for n in told(db, 'TEMPLATE_APPLY_REMINDER') if 'C03' in n.body]
    assert {n.recipient_emp for n in sent} == set(campus_hr(db, 'C03')) and 'TPL-NAS (2)' in sent[0].body
    assert sorted({n.biz_date for n in sent}) == [dt.date(2026, 2, 25), dt.date(2026, 2, 28), dt.date(2026, 3, 7), dt.date(2026, 3, 14)]
    c03 = login(client, CAHR_C03)
    assert apply_template(client, c03, 'TPL-NAS', 'C03').status_code == 200   # after the lock date 02/05: first Apply (BR-39.11)
    assert {(sheet(db, e).status, sheet(db, e).goal_due) for e in nas} == {('Assigned', dt.date(2026, 5, 17))}
    assert not [r for r in listing(client, c03)['rows'] if not r['goal_sheet_id']]
    assert client.get('/api/templates', headers=c03).json()['waiting'] == []


@pytest.mark.br('BR-13.3')
@pytest.mark.req('DR-24')
def test_after_the_mid_year_close_people_not_given_stay_as_khong_duoc_giao(client, db):
    """C05 never pressed Apply on TPL-NAS: until 31/07 its people are "Chưa giao" (Apply still possible); from 01/08 they stay
    in the list as "Không được giao" with the reason, never told to press Apply (review CR020_1 F1)."""
    publish_2026(db)
    go(db, JAN14)
    _apply_all_but(client, login(client, CAHR_C05), 'C05', 'TPL-NAS')
    nas = set(people_of(db, 'C05', 'TPL-NAS'))
    rows = {r['emp_code']: r for r in listing(client, login(client, CAHR_C05))['rows']}
    assert {rows[e]['assign_result'] for e in nas if e in rows} == {'Chưa giao'}
    go(db, dt.date(2026, 8, 1))
    rows = {r['emp_code']: r for r in listing(client, login(client, CAHR_C05))['rows'] if r['emp_code'] in nas}
    assert rows and {r['assign_result'] for r in rows.values()} == {'Không được giao'}
    assert all('không được đánh giá' in r['exception_note'] and 'bấm Apply' not in r['exception_note'] for r in rows.values())


@pytest.mark.br('BR-14.2')
def test_no_template_of_a_campus_hr_goal_sheet_tells_corporate_hr_only(client, db):
    """DES-HRE taken out of TPL-NAS: GS-2026-050 (Trương Hồng Nhung, Campus HR C03) lands in "chưa có template"; NO_TEMPLATE goes
    to the Corporate HR in charge of C03 only, not to EMP-077, who cannot open it (BR-36.9, decision 0023 B3)."""
    publish_2026(db)
    redesignate(client, login(client, CHR_004), 'TPL-NAS', remove=('DES-HRE',))
    go(db, JAN14)
    assert apply_template(client, login(client, CAHR_C03), 'TPL-TCH', 'C03').status_code == 200
    gs = sheet(db, 'EMP-050')
    assert (gs.status, gs.exception_reason) == ('Exception', 'no_template')
    sent_to = {n.recipient_emp for n in told(db, 'NO_TEMPLATE') if 'EMP-050' in n.body}
    assert sent_to == set(corporate_hr_for_campus(db, 'C03')) and 'EMP-077' not in sent_to


@pytest.mark.req('PM-16')
def test_giao_lai_template_on_several_rows_is_refused_as_a_whole(client, db):
    """One row of the lot is stale (revision of another screen): 409, nothing saved, EMP-047 stays "trùng template"."""
    publish_2026(db)
    redesignate(client, login(client, CHR_004), 'TPL-TCH', add=('DES-SRT',))
    go(db, JAN14)
    h = login(client, CAHR_C03)
    for code in ('TPL-TCH', 'TPL-SRT'):
        assert apply_template(client, h, code, 'C03').status_code == 200
    srt, tch = sheet(db, 'EMP-047'), sheet(db, 'EMP-048')
    body = {'sheets': [{'goal_sheet_id': srt.goal_sheet_id, 'revision': srt.revision},
                       {'goal_sheet_id': tch.goal_sheet_id, 'revision': tch.revision - 1}], 'template_code': 'TPL-SRT'}
    r = client.post('/api/goal-sheets/reassign', json=body, headers=h)
    assert r.status_code == 409
    db.expire_all()
    assert (sheet(db, 'EMP-047').status, sheet(db, 'EMP-047').template_code) == ('Exception', None)
