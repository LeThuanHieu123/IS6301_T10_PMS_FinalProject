"""Seed by layers from spec/raw (the extract of the xlsx, v10 since 18/11/2026), never typed by hand (design 04 §6).

Layer L0 (P3): Org Unit, Department, Designation, Employee, Role, User Account, manual roles (CHR / CAHR),
assigned campus. Later layers are added by the increments that own them.
Data rows are recognised by their code pattern, so header and total rows are never counted.
Department and User_Account sheets have no status column: rows are seeded Active (data assumption, G3 finding 15).
"""
import json
import re

from sqlalchemy.orm import Session

from app.core.config import settings
from app.data.access_tables import Role, UserAccount, UserAccountCampus, UserAccountRole
from app.data.org_tables import Department, Designation, Employee, OrgUnit
from app.data.stamp_columns import seed_values

RAW = settings.spec_dir / 'raw'
CAMPUSES = ['C01', 'C02', 'C03', 'C04', 'C05']
ROLE_SHORT = {'ROLE-CHR': 'CHR', 'ROLE-CAHR': 'CAHR', 'ROLE-L1': 'L1', 'ROLE-EMP': 'EMP'}
MANUAL_ROLE = {'Corporate HR': 'ROLE-CHR', 'Campus HR': 'ROLE-CAHR'}     # L1 / Employee are derived (design 04 §3)
EXPECTED_L0 = {'org_unit': 7, 'department': 9, 'designation': 40, 'employee': 78, 'user_account': 62}   # v10: +6 Campus HR; v20: 40 chức danh


def rows(sheet: str, pattern: str) -> list[list[str]]:
    data = json.loads((RAW / f'xlsx_{sheet}.json').read_text(encoding='utf-8'))
    rx = re.compile(pattern)
    out = []
    for r in data:
        cells = r['cells'] + [''] * 20
        if rx.fullmatch(cells[0]):
            out.append(cells)
    return out


def _none(v: str):
    return v or None


def seed_l0(db: Session) -> dict[str, int]:
    for c in rows('Org_Unit', r'ORG-\d\d|HQ|C\d\d'):
        db.add(OrgUnit(org_code=c[0], org_name=c[1], org_type=c[2], parent_org_code=_none(c[4]), city=_none(c[5]),
                       school_level=_none(c[6]), status=c[9] or 'Active'))
    db.flush()
    dept_by_name = {}
    for c in rows('Department', r'DEP-[A-Z]+'):
        db.add(Department(dept_code=c[0], dept_name=c[1], used_at=c[3], status='Active'))
        dept_by_name[c[1]] = c[0]
    db.flush()
    des_by_name = {}
    for c in rows('Designation', r'DES-[A-Z0-9]+'):
        db.add(Designation(designation_code=c[0], name_en=c[1], name_vn=c[2], dept_code=c[3], employee_category=c[5],
                           pms_eligible=c[6]))       # c[7] (Template) is derived: templates list their designations (v9.3, Q-13)
        des_by_name[c[1]] = c[0]
    db.flush()
    emps = rows('Employee', r'EMP-\d{3}')
    for c in emps:      # links (Reports To, functional manager, backup) after every employee exists
        db.add(Employee(emp_code=c[0], full_name=c[1], work_email=c[2].lower(), org_code=c[3], dept_code=dept_by_name[c[4]],
                        designation_code=des_by_name[c[5]], team=_none(c[7]), status=c[13] or 'Active'))
    db.flush()
    for c in emps:
        e = db.get(Employee, c[0])
        e.reports_to, e.functional_manager, e.backup_resource = _none(c[8]), _none(c[10]), _none(c[11])
    db.flush()
    for c in rows('Functional_Role', r'ROLE-(CHR|CAHR|L1|EMP)'):
        db.add(Role(role_code=c[0], role_name=c[1], short=ROLE_SHORT[c[0]]))
    db.flush()
    for c in rows('User_Account', r'[a-z.0-9]+@[a-z.]+'):
        username = c[0].lower()
        db.add(UserAccount(username=username, emp_code=c[1], status='Active', **seed_values()))
        db.flush()
        for part in [p.strip() for p in c[5].split(';') if p.strip()]:
            if part in MANUAL_ROLE:
                db.add(UserAccountRole(username=username, role_code=MANUAL_ROLE[part]))
        campuses = CAMPUSES if c[6].strip() == 'Tất cả' else [p.strip() for p in c[6].split(',') if p.strip()]
        for org in campuses:
            db.add(UserAccountCampus(username=username, org_code=org))
    db.flush()
    return count_l0(db)


def count_l0(db: Session) -> dict[str, int]:
    from sqlalchemy import func, select
    return {t: db.scalar(select(func.count()).select_from(m)) for t, m in
            (('org_unit', OrgUnit), ('department', Department), ('designation', Designation),
             ('employee', Employee), ('user_account', UserAccount))}
