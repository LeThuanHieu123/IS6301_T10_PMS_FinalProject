"""Demo login with JWT (ADR-02). Every request re-reads the account and the employee: a locked account or an
Inactive employee loses access at once, even with an old token (design 04 §3, G2 #14). BR-30.2."""
import datetime as dt

import jwt
from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.context import Actor
from app.core.errors import AuthError
from app.core.roles import roles_of
from app.data.access_tables import UserAccount
from app.data.db import get_db
from app.data.org_tables import Employee


def _usable_account(db: Session, username: str) -> tuple[UserAccount, Employee]:
    acc = db.get(UserAccount, username)
    if acc is None:
        raise AuthError('Tài khoản không tồn tại')
    emp = db.get(Employee, acc.emp_code)
    if acc.status != 'Active' or emp is None or emp.status != 'Active':
        raise AuthError('Tài khoản đã bị khóa hoặc nhân viên đã nghỉ việc')
    return acc, emp


def issue_token(username: str) -> str:
    exp = dt.datetime.now(dt.UTC) + dt.timedelta(hours=settings.jwt_hours)
    return jwt.encode({'sub': username, 'exp': exp}, settings.jwt_secret, algorithm='HS256')


def login(db: Session, username: str, password: str) -> str:
    _usable_account(db, username.strip().lower())
    if password != settings.demo_password:
        raise AuthError('Sai mật khẩu demo')
    return issue_token(username.strip().lower())


def actor_for(db: Session, username: str) -> Actor:
    acc, emp = _usable_account(db, username)
    return Actor(emp_code=acc.emp_code, roles=roles_of(db, acc), username=acc.username, org_code=emp.org_code)


def current_actor(request: Request, authorization: str | None = Header(default=None), db: Session = Depends(get_db)) -> Actor:
    if not authorization or not authorization.lower().startswith('bearer '):
        raise AuthError()
    try:
        claims = jwt.decode(authorization[7:], settings.jwt_secret, algorithms=['HS256'])
    except jwt.PyJWTError as err:
        raise AuthError() from err
    actor = actor_for(db, claims['sub'])
    if request.url.path.startswith('/api/demo'):
        db.info.pop('actor', None)    # Demo tools act as the system (CR-015 mục 3); a scenario step stamps its person (stamps.acting, CR-017)
    else:
        db.info['actor'] = actor      # who saves: app.core.stamps writes người / thời gian cập nhật (CR-015 mục 3)
    return actor
