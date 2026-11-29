"""Người / thời gian tạo và cập nhật của một bản ghi (CR-015 mục 3, decision 0015 B3). The system writes them, like a
code field, when a save succeeds:

- a new row gets all four (created = updated);
- each later change of the row made by a user (save, status change) writes updated_by / updated_at again;
- work the system does on its own (jobs, HRMS sync, seed, reset, the demo clock) never changes "updated"; a row the
  system makes is created by SYS ("Hệ thống"). Times are the system date + real time of day (ADR-10);
- a Demo tools scenario step done for a person (clone a cycle as Campus HR, publish as Corporate HR) is stamped with
  that person, inside acting() (decision 0017 B1, CR-017), so Tạo / Cập nhật match History.

One place does it: a before_flush hook reads the user of the request from `db.info['actor']` (set by
app.core.auth.current_actor, never for /api/demo) and stamps every new or changed row of a table that has the columns. A change that only
touches child rows (roles of an account) calls touch() so the parent row counts as changed too.

Two exceptions write updated_* by hand on every save (review CR-015 F5): Appraisal Policy and Notification Setting,
whose updated_by comes from Data_Dictionary as a link to Employee (no SYS). A policy save without change makes no
version and is refused ("Không có thay đổi"); a notification save without change still writes "cập nhật"."""
import datetime as dt
from contextlib import contextmanager

from sqlalchemy import event
from sqlalchemy.orm import Session

from app.core import clock
from app.core.context import Actor
from app.data.org_tables import Employee
from app.data.stamp_columns import SYS, Created, Updated


def _user(db: Session) -> str | None:
    actor: Actor | None = db.info.get('actor')
    return None if actor is None or actor.is_system else actor.emp_code


def touch(db: Session, obj) -> None:
    """Count obj as changed by the user of the request (a change that only touched its child rows)."""
    who = _user(db)
    if who and hasattr(obj, 'updated_by'):
        obj.updated_by, obj.updated_at = who, clock.now(db)


@contextmanager
def acting(db: Session, actor: Actor):
    """Rows made or changed inside the block are stamped with `actor` (a scenario step done for that person, decision
    0017 B1). Flushed before leaving, so the stamps are written while the person is still set; then the caller is
    back to who it was (a Demo tools call: the system)."""
    before = db.info.get('actor')
    db.info['actor'] = actor
    try:
        yield
        db.flush()
    finally:
        if before is None:
            db.info.pop('actor', None)
        else:
            db.info['actor'] = before


@event.listens_for(Session, 'before_flush')
def _stamp(db: Session, _ctx, _instances) -> None:
    who = _user(db)
    now = None
    for obj in db.new:
        if isinstance(obj, Created) and getattr(obj, 'created_by', None) is None:
            now = now or clock.now(db)
            obj.created_by, obj.created_at = who or SYS, now
        if isinstance(obj, Updated) and getattr(obj, 'updated_by', None) is None:
            now = now or clock.now(db)
            obj.updated_by, obj.updated_at = who or SYS, now
    if not who:
        return
    for obj in db.dirty:
        if isinstance(obj, Updated) and db.is_modified(obj, include_collections=False):
            now = now or clock.now(db)
            obj.updated_by, obj.updated_at = who, now


def _one(db: Session, by: str | None, at: dt.datetime | None) -> dict | None:
    if not by or at is None:
        return None
    emp = db.get(Employee, by) if by != SYS else None
    return {'by': by, 'name': emp.full_name if emp else 'Hệ thống', 'at': at.astimezone(clock.TZ).isoformat(timespec='minutes')}


def out(db: Session, obj) -> dict:
    """{'created': {by, name, at} | None, 'updated': {...}} for the API rows."""
    return {'created': _one(db, getattr(obj, 'created_by', None), getattr(obj, 'created_at', None)),
            'updated': _one(db, getattr(obj, 'updated_by', None), getattr(obj, 'updated_at', None))}
