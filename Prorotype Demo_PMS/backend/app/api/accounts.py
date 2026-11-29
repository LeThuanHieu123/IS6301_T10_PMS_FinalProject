"""Menu 8.3 Access Management (PM-03: Corporate HR every account, Campus HR his campus, DR-46):
accounts, manual roles, campus phụ trách, lock / unlock,
fixed data scope of each role."""
from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, model_validator
from sqlalchemy.orm import Session

from app.api.stamp_models import Stamps
from app.core.permissions import Granted, require
from app.data.db import get_db
from app.services.access import accounts, lock, role_scopes

router = APIRouter(prefix='/api')
Campus = Literal['C01', 'C02', 'C03', 'C04', 'C05']


class RolesIn(BaseModel):
    manual_roles: list[Literal['CHR', 'CAHR']]    # L1 and Employee are assigned by the system (docx 3.6)
    campuses: list[Campus] = []
    note: str | None = None                       # Ghi chú, rich text (CR-015 mục 4)

    @model_validator(mode='after')
    def _campus_only_for_chr(self):
        if self.campuses and 'CHR' not in self.manual_roles:
            raise ValueError('Campus phụ trách chỉ dành cho Corporate HR')    # xlsx User_Account column
        return self


class CreateIn(RolesIn):
    emp_code: str


class ManagedAccountOut(Stamps):
    username: str
    emp_code: str
    full_name: str
    org_code: str
    designation: str
    employee_status: str
    status: str
    manual_roles: list[str]
    roles: list[str]
    campuses: list[str]
    allowed_actions: list[str]
    protected: str | None = None        # DR-46: why Campus HR cannot lock / edit this account
    note: str | None = None


class RoleInfo(BaseModel):
    code: str
    name: str
    assigned: Literal['manual', 'auto']
    how: str
    scope: str


class PermissionInfo(BaseModel):
    id: str
    key: str
    cells: dict[str, str]
    system: bool


class RoleScopesOut(BaseModel):
    roles: list[RoleInfo]
    permissions: list[PermissionInfo]


@router.get('/accounts', response_model=list[ManagedAccountOut])
def list_accounts(found: list[Granted] = Depends(require('PM-03', 'R')), db: Session = Depends(get_db)):
    return accounts.list_accounts(db, found)


@router.post('/accounts', response_model=ManagedAccountOut)
def create_account(data: CreateIn, found: list[Granted] = Depends(require('PM-03', 'C')), db: Session = Depends(get_db)):
    return accounts.create(db, found[0].actor, data.emp_code, data.manual_roles, data.campuses, data.note)


@router.patch('/accounts/{username}', response_model=ManagedAccountOut)
def edit_roles(username: str, data: RolesIn, found: list[Granted] = Depends(require('PM-03', 'U')), db: Session = Depends(get_db)):
    return accounts.update_roles(db, found[0].actor, username, data.manual_roles, data.campuses, data.note)


@router.post('/accounts/{username}/lock', response_model=ManagedAccountOut)
def lock_account(username: str, found: list[Granted] = Depends(require('PM-03', 'U')), db: Session = Depends(get_db)):
    acc = accounts.get(db, username)
    lock.lock(db, found[0].actor, acc)
    return accounts.row(db, found[0].actor, acc)


@router.post('/accounts/{username}/unlock', response_model=ManagedAccountOut)
def unlock_account(username: str, found: list[Granted] = Depends(require('PM-03', 'U')), db: Session = Depends(get_db)):
    acc = accounts.get(db, username)
    lock.unlock(db, found[0].actor, acc)
    return accounts.row(db, found[0].actor, acc)


@router.get('/roles/scopes', response_model=RoleScopesOut)
def get_role_scopes(_: list[Granted] = Depends(require('PM-03', 'R')), db: Session = Depends(get_db)):
    return role_scopes.role_scopes(db)
