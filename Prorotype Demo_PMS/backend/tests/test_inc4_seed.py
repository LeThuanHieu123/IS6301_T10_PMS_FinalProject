"""INC-4 sample data (sheet Local_Config_CR, scenarios S-CAMPUS2026, S-REQ2026; brief INC-04 AC-1), REQ codes made by
the system (DR-44), lock date auto-reject with its notification (BR-39.7, TS-27.2 on the sample REQ of C03)."""
import datetime as dt

import pytest
from conftest import login
from inc4_helpers import CAHR_C02, CAHR_C03, CHR_007, campus, detail, go, requests_2026
from sqlalchemy import select

from app.data.campus_tables import CampusRequest
from app.data.system_tables import Notification
from app.data.template_tables import CampusTemplate

TABLE_A = {('TPL-TCH', 'C01'): 'Applied', ('TPL-TCH', 'C02'): 'Applied', ('TPL-TCH', 'C03'): 'Rejected', ('TPL-TCH', 'C04'): 'Applied',
           ('TPL-TCH', 'C05'): 'Applied', ('TPL-AST', 'C04'): 'Applied', ('TPL-NAS', 'C05'): 'Applied'}   # v19: approved then Applied 14/01


@pytest.mark.br('BR-41.1', 'BR-40.1', 'BR-40.2', 'BR-39.7')
@pytest.mark.ts('TS-27.2')
@pytest.mark.req('DR-44@INC-4', 'TR-campus_template.lock_date_reached>rejected', 'TR-campus_request.lock_date_reached>rejected')
def test_local_config_cr_after_lock_date(db):
    requests_2026(db)
    go(db, dt.date(2026, 4, 25))
    pending = db.scalar(select(CampusRequest).where(CampusRequest.status == 'Waiting Approval'))
    assert (pending.org_code, pending.template_code, pending.requested_by) == ('C03', 'TPL-TCH', 'EMP-050')
    go(db, dt.date(2026, 5, 1))
    assert pending.status == 'Waiting Approval'                         # 01/05 is still inside the window
    go(db, dt.date(2026, 5, 2))
    rows = {(c.template_code, c.org_code): c for c in db.scalars(select(CampusTemplate))}
    assert len(rows) == 35
    for key, ct in rows.items():
        assert ct.status == TABLE_A.get(key, 'Applied'), key
        assert ct.base_version == 1 and ct.current_snapshot_id is not None
    assert [x['key'] for x in rows[('TPL-TCH', 'C02')].override_lines] == ['rubric:COM-01']
    assert [x['key'] for x in rows[('TPL-AST', 'C04')].override_lines] == ['kpi:COM-01', 'kpi:COM-02']
    assert rows[('TPL-TCH', 'C03')].override_lines == []                 # REQ of C03 never approved: bản gốc v1
    reqs = list(db.scalars(select(CampusRequest).order_by(CampusRequest.req_code)))
    got = [(r.req_code, r.template_code, r.org_code, r.requested_by, f'{r.requested_at:%d/%m/%Y}', r.status, r.reviewed_by) for r in reqs]
    assert got == [('REQ-001', 'TPL-TCH', 'C02', 'EMP-041', '10/01/2026', 'Approved', 'EMP-007'),
                   ('REQ-002', 'TPL-AST', 'C04', 'EMP-060', '12/01/2026', 'Rejected', 'EMP-011'),
                   ('REQ-003', 'TPL-AST', 'C04', 'EMP-060', '14/01/2026', 'Approved', 'EMP-012'),
                   ('REQ-004', 'TPL-NAS', 'C05', 'EMP-069', '20/03/2026', 'Withdrawn', None),      # DR-44: numbered in send order
                   ('REQ-005', 'TPL-TCH', 'C03', 'EMP-050', '20/04/2026', 'Rejected', 'SYS')]
    assert reqs[1].review_comment == 'Teaching Quality là trọng tâm của trợ giảng, không giảm dưới 50%'
    assert reqs[3].review_comment == 'Campus HR tự rút ngày 25/03/2026 để rà lại số liệu; status quay về Applied'   # as xlsx
    assert reqs[4].review_comment == ('Tự từ chối ngày 02/05/2026: đã tới ngày khóa điều chỉnh mục tiêu của CYC-2026 (C03); '
                                      'gửi lại được khi chu kỳ Closed')
    told = db.scalars(select(Notification.recipient_emp).where(Notification.event_code == 'REQUEST_AUTO_REJECTED'))
    assert sorted(told) == ['EMP-050', 'EMP-077']                       # both Campus HR of C03


@pytest.mark.br('BR-40.2', 'BR-10.1')
@pytest.mark.req('DR-44@INC-4', 'PM-11', 'PM-12', 'TR-rubric.apply_campus_version>customized')
def test_campus_hr_sees_bản_đang_dùng_of_own_campus(client, db):
    requests_2026(db)
    h = login(client, CAHR_C02)
    d = detail(client, h, 'TPL-TCH')
    c = d['campus']
    assert (c['org_code'], c['status'], c['current'], c['has_current']) == ('C02', 'Applied', 'v1 + phần riêng (1)', True)
    com01 = next(p for k in d['kras'] for p in k['kpis'] if p['kpi_code'] == 'COM-01')
    assert com01['rubric_campus'] is True and com01['rubric'][0]['range_from'] == 4.6 and com01['rubric'][4]['range_from'] == 4.0
    assert [r['org_code'] for r in d['campuses']] == ['C02']             # only his campus (BR-10.1)
    assert client.get('/api/campus-requests/REQ-003', headers=h).status_code == 403   # a C04 request
    mine = client.get('/api/campus-requests', headers=h).json()          # tab Yêu cầu sửa đổi (v18, DR-50)
    assert mine['waiting_templates'] == 0
    assert [(g['template_code'], [r['req_code'] for r in g['requests']]) for g in mine['groups']] == [('TPL-TCH', ['REQ-001'])]
    h3 = login(client, CAHR_C03)
    assert campus(client, h3, 'TPL-TCH')['pending_request'] == 'REQ-005'
    hc = login(client, CHR_007)
    tab = client.get('/api/campus-requests', headers=hc).json()
    assert tab['waiting_templates'] == 1 and [g['template_code'] for g in tab['groups']] == ['TPL-TCH', 'TPL-AST', 'TPL-NAS']
    assert [(r['req_code'], r['org_code'], r['status']) for r in tab['groups'][0]['requests']] == [('REQ-005', 'C03', 'Waiting Approval'),
                                                                                                   ('REQ-001', 'C02', 'Approved')]
    assert detail(client, hc, 'TPL-TCH')['campus'] is None and len(detail(client, hc, 'TPL-TCH')['campuses']) == 5
    one = client.get('/api/campus-requests/REQ-001', headers=hc).json()
    assert one['lines'][0]['key'] == 'rubric:COM-01' and one['lines'][0]['rubric_new'][0]['range_from'] == 4.6
    assert one['lines'][0]['old'].startswith('1A từ 4.8') and 'description cả 10 mức' in one['lines'][0]['new']
