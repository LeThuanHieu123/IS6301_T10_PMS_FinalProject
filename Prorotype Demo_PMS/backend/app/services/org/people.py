"""How a person, a manager and a backup resource are shown (BR-29.1, BR-30.1, BR-45.1; decision 0004).

- L1 = Reports To in the HRMS profile; the functional manager is never the L1 (BR-29.1).
- Backup resource comes from HRMS, PMS only reads it (BR-45.1). A backup can act only when he is Active and has an
  Active PMS account (decision 0004, interpretation approved 08/11/2026).
- A Reports To who left (Inactive) is never shown by name on the org chart: the position shows
  "Vị trí trống · Backup đang làm thay: <tên>" (BR-30.1).
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.data.access_tables import UserAccount
from app.data.org_tables import Employee


def backup_usable(db: Session, emp_code: str | None) -> bool:
    if not emp_code:
        return False
    emp = db.get(Employee, emp_code)
    acc = db.scalar(select(UserAccount).where(UserAccount.emp_code == emp_code))
    return emp is not None and emp.status == 'Active' and acc is not None and acc.status == 'Active'


def display_name(db: Session, emp_code: str | None) -> str:
    """Full name for History columns and "last updated by"; no code = the System (jobs)."""
    if not emp_code:
        return 'Hệ thống'
    emp = db.get(Employee, emp_code)
    return emp.full_name if emp else emp_code


def person_ref(db: Session, emp_code: str | None) -> dict | None:
    emp = db.get(Employee, emp_code) if emp_code else None
    return {'emp_code': emp.emp_code, 'full_name': emp.full_name} if emp else None


def backup_of(db: Session, emp: Employee) -> dict | None:
    """BR-45.1: the backup resource of a person, read only."""
    ref = person_ref(db, emp.backup_resource)
    return {**ref, 'usable': backup_usable(db, emp.backup_resource)} if ref else None


def vacancy_label(db: Session, gone: Employee) -> str:
    """BR-30.1: label of the position of an L1 who left and has no replacement yet."""
    if backup_usable(db, gone.backup_resource):
        b = db.get(Employee, gone.backup_resource)
        return f'Vị trí trống · Backup đang làm thay: {b.full_name} ({b.emp_code})'
    return 'Vị trí trống · Chưa có backup làm thay được'


def upline_of(db: Session, emp: Employee) -> dict | None:
    """Reports To of a person (= L1, BR-29.1). When that L1 left, show the vacant position instead (BR-30.1)."""
    if not emp.reports_to:
        return None
    boss = db.get(Employee, emp.reports_to)
    if boss.status == 'Active':
        return {'emp_code': boss.emp_code, 'full_name': boss.full_name, 'label': None}
    return {'emp_code': None, 'full_name': None, 'label': vacancy_label(db, boss)}


def upline_named(db: Session, emp: Employee) -> dict | None:
    """DR-38: in 7.2, Corporate HR / Campus HR (who may see people who left, DR-37) see the L1 who left by name,
    "<mã> <tên> (đã nghỉ) · <backup đang làm thay>"; everybody else and every other screen keep upline_of."""
    up = upline_of(db, emp)
    if up is None or up['emp_code'] is not None:
        return up
    boss = db.get(Employee, emp.reports_to)
    tail = vacancy_label(db, boss).removeprefix('Vị trí trống · ')
    return {'emp_code': boss.emp_code, 'full_name': boss.full_name, 'label': f'{boss.emp_code} {boss.full_name} (đã nghỉ) · {tail}'}


def upline_text(db: Session, emp: Employee) -> str | None:
    """One line above a chart root whose L1 sits outside the chart."""
    up = upline_of(db, emp)
    if up is None:
        return None
    return f'Báo cáo cho: {up["label"] or f"{up["full_name"]} ({up["emp_code"]})"}'
