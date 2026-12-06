"""8.3 "Xem phạm vi dữ liệu của từng role": fixed in the system, read from the spec (docx 3.2, 3.6; Role_Permission).
Nothing here is editable: L1 and Employee are assigned by the system, Corporate HR / Campus HR by hand in 8.3."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.spec import ROLES, get_spec
from app.data.access_tables import Role

ROLE_INFO = {   # docx 3.2 (scope inherits along the Org Unit tree), 3.6 (role vs designation), design 04 §3, decision 0008
    'CHR': ('manual', 'Gán tay ở 8.3', 'Mọi campus; campus phụ trách chỉ để chia việc, không giới hạn quyền (BR-12.1)'),
    'CAHR': ('manual', 'Gán tay ở 8.3, chỉ cho nhân viên thuộc một campus (decision 0008)', 'Campus của mình (Org Unit của nhân viên giữ role)'),
    'L1': ('auto', 'Hệ thống tự gán: có direct report mang role Employee, hoặc là backup của L1 đã nghỉ (BR-29, BR-45)',
           'Org chart, hồ sơ: đơn vị mình theo cây Org Unit (nhân viên ở HQ: mọi campus) cộng direct report '
           '(kể cả team làm thay); chỉ nhân viên Active'),
    'EMP': ('auto', 'Hệ thống tự gán: tài khoản và nhân viên Active, chức danh PMS eligible, thuộc campus (quy tắc tạm tới INC-5)',
            'Dữ liệu đánh giá của chính mình; org chart, hồ sơ: đơn vị mình theo cây Org Unit (nhân viên ở HQ: mọi campus), '
            'chỉ nhân viên Active (PM-02)'),
}


def _cell(grant) -> str:
    rights = ''.join(r for r in 'CRUAX' if r in grant.rights)
    return f'{rights}/{grant.scope}' + (f' {grant.condition}' if grant.condition else '')


def role_scopes(db: Session) -> dict:
    names = {short: name for short, name in db.execute(select(Role.short, Role.role_name))}
    roles = [{'code': r, 'name': names.get(r, r), 'assigned': ROLE_INFO[r][0], 'how': ROLE_INFO[r][1], 'scope': ROLE_INFO[r][2]}
             for r in ('CHR', 'CAHR', 'L1', 'EMP')]
    perms = [{'id': p.id, 'key': p.key, 'cells': {r: _cell(p.grants[r]) if r in p.grants else '' for r in ROLES},
              'system': p.system} for p in get_spec().permissions.values()]
    return {'roles': roles, 'permissions': perms}
