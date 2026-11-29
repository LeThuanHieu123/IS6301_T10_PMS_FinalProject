"""INC-4 lock date of the adjustment window (CYC-2026: 02/05/2026): TS-27.2, TS-27.3, BR-39.6, BR-39.7
(brief INC-04 AC-8)."""
import datetime as dt

import pytest
from conftest import login
from inc4_helpers import (
    CAHR_C02,
    CAHR_C03,
    CHR_004,
    CHR_007,
    apply,
    campus,
    campus_2026,
    content_of,
    detail,
    form_of,
    go,
    propose,
    requests_2026,
    version,
)
from sqlalchemy import select

from app.core import clock
from app.data.campus_tables import CampusRequest
from app.data.system_tables import Notification


def _nas_v2(client, db):
    """TPL-NAS v2 published on 10/03/2026 with a new description of OPS-01 (the docx 5.2 E example)."""
    go(db, dt.date(2026, 3, 10))
    h = login(client, CHR_004)
    d = detail(client, h, 'TPL-NAS')
    assert client.post('/api/templates/TPL-NAS/revoke', json={'revision': d['revision'], 'reason': 'Sửa OPS-01'}, headers=h).status_code == 200
    d = detail(client, h, 'TPL-NAS')
    p = next(p for k in d['kras'] for p in k['kpis'] if p['kpi_code'] == 'OPS-01')
    lv = [{'level_code': x['level_code'], 'enabled': x['enabled'] == 'Y', 'range_from': x['range_from'],
           'description': x['description'] + (' trong SLA đã cam kết' if x['level_code'] == '3A' else '')} for x in p['rubric']]
    d = client.put('/api/templates/TPL-NAS/rubrics/OPS-01', json={'revision': d['revision'], 'levels': lv}, headers=h).json()
    assert client.post('/api/templates/TPL-NAS/publish', json={'revision': d['revision']}, headers=h).json()['version'] == 2


@pytest.mark.ts('TS-27.2')
@pytest.mark.br('BR-39.7', 'BR-40.5')
@pytest.mark.req('TR-campus_template.lock_date_reached>rejected')
def test_ts27_c02_keeps_old_ops01_rubric_auto_rejected_on_lock_date(client, db):
    campus_2026(db)
    _nas_v2(client, db)
    go(db, dt.date(2026, 4, 25))
    h = login(client, CAHR_C02)
    c = campus(client, h, 'TPL-NAS')
    assert [x['key'] for x in c['changes']] == ['rubric:OPS-01']
    out = version(client, h, 'TPL-NAS', 'C02', ['rubric:OPS-01'], c['revision']).json()
    assert out['status_after'] == 'Waiting Approval'
    go(db, dt.date(2026, 5, 2))
    r = db.get(CampusRequest, out['req_code'])
    assert (r.status, r.reviewed_by) == ('Rejected', 'SYS') and r.review_comment.startswith('Tự từ chối ngày 02/05/2026')
    c = campus(client, h, 'TPL-NAS')
    assert (c['status'], c['base_version'], c['current']) == ('Rejected', 1, 'v1')       # bản đang dùng stays v1
    told = set(db.scalars(select(Notification.recipient_emp).where(Notification.event_code == 'REQUEST_AUTO_REJECTED')))
    assert told == {'EMP-041', 'EMP-076'}


@pytest.mark.ts('TS-27.3')
@pytest.mark.br('BR-39.6')
def test_ts27_c03_cannot_apply_or_send_from_the_lock_date(client, db):
    requests_2026(db)
    go(db, dt.date(2026, 5, 2))
    h = login(client, CAHR_C03)
    d = detail(client, h, 'TPL-TCH')
    c = d['campus']
    assert c['status'] == 'Rejected' and c['lock_date'] == '2026-05-02'
    assert 'apply_original' not in c['allowed_actions'] and 'propose' not in c['allowed_actions']
    assert c['blocked']['propose'].startswith('Từ ngày khóa điều chỉnh mục tiêu 02/05/2026 của CYC-2026 (C03)')
    a = apply(client, h, 'TPL-TCH', 'C03', 'original', c['revision'])
    assert a.status_code == 409 and a.json()['code'] == 'BR-39.6'
    s = propose(client, h, 'TPL-TCH', 'C03', form_of(content_of(d), {'KRA-01': '35', 'KRA-02': '30'}), c['revision'])
    assert s.status_code == 409 and s.json()['code'] == 'BR-39.6'
    assert campus(client, h, 'TPL-TCH')['current'] == 'v1'


@pytest.mark.br('BR-39.6')
def test_corporate_hr_cannot_approve_from_the_lock_date(client, db):
    requests_2026(db)                                                    # request of C03 waiting on 25/04
    clock.set_today(db, dt.date(2026, 5, 2))                             # lock date, before the night job ran
    r = db.scalar(select(CampusRequest).where(CampusRequest.status == 'Waiting Approval'))
    h = login(client, CHR_007)
    shown = client.get(f'/api/campus-requests/{r.req_code}', headers=h).json()
    assert 'approve' not in shown['allowed_actions'] and shown['blocked']['approve'].startswith('Từ ngày khóa')
    no = client.post(f'/api/campus-requests/{r.req_code}/approve', json={}, headers=h)
    assert no.status_code == 409 and no.json()['code'] == 'BR-39.6'
