"""Response shapes of menu 7.1 / 7.2 (shared by org_structure.py and employees.py)."""
from typing import Literal

from pydantic import BaseModel


class PersonRef(BaseModel):
    emp_code: str
    full_name: str


class BackupRef(PersonRef):
    usable: bool                  # Active and has an Active PMS account (decision 0004)


class Upline(BaseModel):
    emp_code: str | None          # None when that L1 left: the vacant position is shown instead (BR-30.1)
    full_name: str | None
    label: str | None


class DeptCount(BaseModel):
    dept_code: str
    dept_name: str
    active_count: int
    allowed_actions: list[str]


class UnitOut(BaseModel):
    org_code: str
    org_name: str
    org_type: str
    parent_org_code: str | None
    city: str | None
    active_count: int
    subtree_active_count: int
    allowed_actions: list[str]
    departments: list[DeptCount]


class OverviewOut(BaseModel):
    units: list[UnitOut]


class ChartNode(BaseModel):
    key: str
    kind: Literal['person', 'vacancy']
    emp_code: str | None
    full_name: str | None
    designation: str
    dept_name: str
    label: str | None             # vacancy: "Vị trí trống · Backup đang làm thay: <tên>"
    backup: BackupRef | None      # vacancy only (the backup of the L1 who left)
    upline: str | None            # roots only: "Báo cáo cho: …"
    direct_report_count: int      # boxes right below on the whole-group chart (Active people + vacant boxes), any department
    children: list['ChartNode']


class ChartOut(BaseModel):
    org_code: str
    org_name: str
    dept_code: str | None
    dept_name: str | None
    roots: list[ChartNode]


class PanelOut(BaseModel):
    emp_code: str
    full_name: str
    org_code: str
    org_name: str
    dept_code: str
    dept_name: str
    designation_code: str
    designation: str
    reports_to: Upline | None
    backup: BackupRef | None
    status: str


class DirectoryRow(PanelOut):
    work_email: str
    category: str
    functional_manager: PersonRef | None
    team: str | None
    has_account: bool | None = None          # Corporate HR only (PM-03); null for other roles
    account_status: str | None = None


class DirectoryOut(BaseModel):
    rows: list[DirectoryRow]
    can_see_inactive: bool


class DepartmentOut(BaseModel):
    dept_code: str
    dept_name: str
    used_at: str
    status: str


class DesignationOut(BaseModel):
    designation_code: str
    name_en: str
    name_vn: str
    dept_code: str
    dept_name: str
    employee_category: str
    pms_eligible: str
    allowed_actions: list[str]


class EligibleIn(BaseModel):
    pms_eligible: Literal['Y', 'N']
