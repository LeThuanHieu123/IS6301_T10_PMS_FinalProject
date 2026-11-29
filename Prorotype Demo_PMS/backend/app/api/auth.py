"""Login and "who am I" (roles + menu for the left bar)."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core import auth, clock
from app.core.auth import current_actor
from app.core.config import settings
from app.core.context import Actor
from app.core.spec import get_spec
from app.data.db import get_db
from app.data.org_tables import Employee

router = APIRouter(prefix='/api')


class LoginIn(BaseModel):
    username: str
    password: str


class TokenOut(BaseModel):
    token: str


class MenuItem(BaseModel):
    id: str
    menu: str
    sub: str


class MeOut(BaseModel):
    username: str
    emp_code: str
    full_name: str
    org_code: str
    roles: list[str]
    menu: list[MenuItem]
    today: str
    demo_mode: bool


@router.post('/auth/login', response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    return TokenOut(token=auth.login(db, data.username, data.password))


@router.get('/auth/me', response_model=MeOut)
def me(actor: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    emp = db.get(Employee, actor.emp_code)
    menus = get_spec().menu_for(set(actor.roles))
    return MeOut(username=actor.username, emp_code=actor.emp_code, full_name=emp.full_name, org_code=emp.org_code,
                 roles=sorted(actor.roles), menu=[MenuItem(id=m['id'], menu=m['menu'], sub=m['sub']) for m in menus],
                 today=clock.today(db).isoformat(), demo_mode=settings.demo_mode)
