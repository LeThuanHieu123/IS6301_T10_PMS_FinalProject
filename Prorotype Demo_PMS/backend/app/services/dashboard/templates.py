"""Status, requests and frequently changed fields (D3)."""
from collections import Counter

from sqlalchemy import select

from app.data.campus_tables import CampusRequest
from app.data.template_tables import CampusTemplate, Template
from app.services.dashboard.tables import table


def campus_data(db, cycles):
    ids = [c.id for c in cycles]
    templates = list(db.scalars(select(CampusTemplate).where(CampusTemplate.cycle_id.in_(ids))
                                .order_by(CampusTemplate.org_code, CampusTemplate.template_code)))
    requests = list(db.scalars(select(CampusRequest).where(CampusRequest.cycle_id.in_(ids))
                               .order_by(CampusRequest.requested_at.desc(), CampusRequest.req_code)))
    return templates, requests


def d3(db, scope, cycles, filters, day):
    selected = [c for c in cycles if (not filters.org or c.org_code == filters.org)
                and ('CHR' in scope.roles or c.org_code in scope.campuses)]
    templates, requests = campus_data(db, selected)
    local = Counter((t.org_code, t.status) for t in templates)
    waiting = Counter((r.org_code, r.status) for r in requests)
    changes = Counter(line['key'].partition(':') for r in requests if r.status != 'Withdrawn' for line in r.change_lines
                      if line.get('key'))
    labels = {'kra': 'KRA / trọng số', 'kpi': 'KPI / trọng số', 'rubric': 'Rubric KPI'}
    reports = [
        table('Template theo campus', ('Campus', 'Template', 'Bản gốc', 'Trạng thái'),
              ([t.org_code, t.template_code, t.base_version, t.status] for t in templates)),
        table('Số template theo trạng thái', ('Campus', 'Trạng thái', 'Số template'),
              ([org, status, n] for (org, status), n in sorted(local.items()))),
        table('Số yêu cầu theo trạng thái', ('Campus', 'Trạng thái', 'Số yêu cầu'),
              ([org, status, n] for (org, status), n in sorted(waiting.items()))),
        table('Yêu cầu sửa đổi', ('Mã yêu cầu', 'Campus', 'Template', 'Trạng thái', 'Ngày chờ'),
              ([r.req_code, r.org_code, r.template_code, r.status,
                max(0, (day - r.requested_at.date()).days) if r.status == 'Waiting Approval' else None] for r in requests)),
        table('KRA / KPI được thay đổi nhiều nhất', ('Nội dung', 'Mã', 'Số lần'),
              ([labels.get(kind, kind), code, n] for (kind, _, code), n in changes.most_common())),
    ]
    if 'CHR' in scope.roles and not filters.org:
        base = Counter(db.scalars(select(Template.status)))
        reports.insert(0, table('Trạng thái bản gốc hiện tại', ('Trạng thái', 'Số template'), sorted(base.items())))
    return reports
