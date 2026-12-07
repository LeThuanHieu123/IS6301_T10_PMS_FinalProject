"""Docs v29 (decision 0037), the requests of menu 2.2: Send for Approval tells the Corporate HR in charge of the campus,
nobody in charge → every Corporate HR, as DR-43 (BR-41.7, REQUEST_SUBMITTED); a rejection tells the Campus HR of the campus
with the reason (BR-41.8, REQUEST_REJECTED)."""
import datetime as dt

import pytest
from conftest import login
from inc4_helpers import CAHR_C02, CHR_007, content_of, detail, form_of, lowered_com01, propose
from inc5_helpers import go, told
from sqlalchemy import delete

from app.data.access_tables import UserAccountCampus
from app.scenarios.inc3_library import publish_2026
from app.services.access.hr_people import campus_hr, corporate_hr


def _send_tch_c02(client, db) -> str:
    """Campus HR of C02 (EMP-041) sends a lower COM-01 for TPL-TCH on 10/01/2026."""
    publish_2026(db)
    go(db, dt.date(2026, 1, 10))
    h = login(client, CAHR_C02)
    tch = detail(client, h, 'TPL-TCH')
    sent = propose(client, h, 'TPL-TCH', 'C02', {**form_of(content_of(tch)), 'rubrics': {'COM-01': lowered_com01(tch)}},
                   tch['campus']['revision'])
    assert sent.status_code == 200, sent.text
    return sent.json()['req_code']


@pytest.mark.br('BR-41.7')
def test_send_for_approval_tells_the_corporate_hr_in_charge_of_the_campus(client, db):
    """C02 is in the campus phụ trách of EMP-003 (Tất cả), EMP-007 and EMP-008: only they are told, not EMP-011 (C04)."""
    req = _send_tch_c02(client, db)
    got = told(db, 'REQUEST_SUBMITTED')
    assert {n.recipient_emp for n in got} == {'EMP-003', 'EMP-007', 'EMP-008'}
    assert got[0].title == 'Có yêu cầu sửa đổi mới'
    assert got[0].body == f'Campus C02 gửi yêu cầu {req} (TPL-TCH) chờ duyệt ở menu 2.2, tab Yêu cầu sửa đổi.'
    assert got[0].link == f'/library/requests/{req}'


@pytest.mark.br('BR-41.7')
def test_send_for_approval_with_nobody_in_charge_tells_every_corporate_hr(client, db):
    """Nobody has C02 in campus phụ trách (menu 8.3) any more: every Active Corporate HR is told (DR-43)."""
    db.execute(delete(UserAccountCampus).where(UserAccountCampus.org_code == 'C02'))
    db.flush()
    _send_tch_c02(client, db)
    assert {n.recipient_emp for n in told(db, 'REQUEST_SUBMITTED')} == set(corporate_hr(db))


@pytest.mark.br('BR-41.8', 'BR-11.1')
def test_reject_tells_the_campus_hr_with_the_reason(client, db):
    """EMP-007 rejects: every Campus HR of C02 is told with the reason."""
    req = _send_tch_c02(client, db)
    why = 'Mức COM-01 thấp hơn chuẩn chung, giữ như bản gốc'
    r = client.post(f'/api/campus-requests/{req}/reject', json={'reason': why}, headers=login(client, CHR_007))
    assert r.status_code == 200, r.text
    got = told(db, 'REQUEST_REJECTED')
    assert {n.recipient_emp for n in got} == set(campus_hr(db, 'C02')) and 'EMP-041' in {n.recipient_emp for n in got}
    assert got[0].title == 'Yêu cầu bị từ chối'
    assert got[0].body == f'Yêu cầu {req} (TPL-TCH) bị từ chối: {why}.'
    assert not told(db, 'REQUEST_APPROVED')
