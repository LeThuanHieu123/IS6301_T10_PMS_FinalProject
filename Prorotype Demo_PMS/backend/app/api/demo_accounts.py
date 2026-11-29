"""Demo tools: account list (login screen, switch-user bar) and switch user."""
from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.auth import TokenOut
from app.api.demo_guard import demo_router
from app.core import auth
from app.core.auth import current_actor
from app.core.context import Actor
from app.data.access_tables import UserAccount
from app.data.db import get_db
from app.data.org_tables import Designation, Employee

router = demo_router()


class AccountOut(BaseModel):
    username: str
    emp_code: str
    full_name: str
    org_code: str
    designation: str
    status: str


class SwitchIn(BaseModel):
    username: str


@router.get('/accounts', response_model=list[AccountOut])
def accounts(db: Session = Depends(get_db)):
    """Account list for the demo login screen and the switch-user bar (no data beyond what the login page needs)."""
    q = (select(UserAccount, Employee, Designation).join(Employee, Employee.emp_code == UserAccount.emp_code)
         .join(Designation, Designation.designation_code == Employee.designation_code).order_by(Employee.org_code, Employee.emp_code))
    return [AccountOut(username=a.username, emp_code=e.emp_code, full_name=e.full_name, org_code=e.org_code,
                       designation=d.name_en, status=a.status) for a, e, d in db.execute(q)]


@router.post('/switch-user', response_model=TokenOut)
def switch_user(data: SwitchIn, _: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    auth.actor_for(db, data.username)          # same checks as login: account Active, employee Active
    return TokenOut(token=auth.issue_token(data.username))
