"""Audit log: every status change, who really did it, on behalf of whom, why (BR-29.3, BR-45.2)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import clock
from app.core.context import Actor
from app.data.system_tables import AuditLog


def log(db: Session, *, entity: str, key: str, event: str, actor: Actor, actor_role: str,
        from_status: str | None = None, to_status: str | None = None, on_behalf_of: str | None = None,
        reason: str | None = None) -> AuditLog:
    row = AuditLog(entity=entity, entity_key=key, event=event, from_status=from_status, to_status=to_status,
                   actor_emp=actor.emp_code, actor_role=actor_role, on_behalf_of=on_behalf_of, reason=reason,
                   biz_date=clock.today(db), biz_at=clock.now(db), real_at=clock.real_now())
    db.add(row)
    return row


def history(db: Session, entity: str, key: str) -> list[AuditLog]:
    """Audit rows of one record, oldest first (History tabs)."""
    return list(db.scalars(select(AuditLog).where(AuditLog.entity == entity, AuditLog.entity_key == key)
                           .order_by(AuditLog.biz_at, AuditLog.id)))
