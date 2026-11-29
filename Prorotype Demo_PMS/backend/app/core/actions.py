"""One mechanism for "can this user do X on this object?" (design 04 §2, G3 finding 13).

An Action names the permission row (PM-xx + right) and a guard (business conditions with their BR / DR code).
- allowed_actions(...) builds the `allowed_actions` list that the API returns for a detail or a list row;
- ensure(...) is called by the write API before doing the action.
Both run the same permission pick and the same guard, so a button that shows is always accepted by the API, and a
hidden button is always refused.
"""
from collections.abc import Callable
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core.context import Actor
from app.core.errors import Forbidden, RuleError
from app.core.permissions import Granted, grants, pick

Guard = Callable[[Session, Actor, Granted, object], tuple[str, str] | None]   # None = allowed; else (BR / DR code, message)


@dataclass(frozen=True)
class Action:
    name: str
    pm_id: str
    right: str
    guard: Guard | None = None
    own_appraisal: bool = False          # appraisal data of the actor himself: Employee grant only (permissions.pick)


def evaluate(db: Session, actor: Actor, action: Action, obj, relations: set[str]) -> tuple[Granted | None, tuple[str, str] | None]:
    g = pick(grants(actor, action.pm_id, action.right), relations, action.own_appraisal)
    if g is None:
        return None, (action.pm_id, 'Bạn không có quyền thực hiện thao tác này trên đối tượng này')
    blocked = action.guard(db, actor, g, obj) if action.guard else None
    return g, blocked


def allowed_actions(db: Session, actor: Actor, actions: list[Action], obj, relations: set[str]) -> list[str]:
    out = []
    for a in actions:
        g, blocked = evaluate(db, actor, a, obj, relations)
        if g is not None and blocked is None:
            out.append(a.name)
    return out


def ensure(db: Session, actor: Actor, action: Action, obj, relations: set[str]) -> Granted:
    g, blocked = evaluate(db, actor, action, obj, relations)
    if g is None:
        raise Forbidden(*blocked)
    if blocked is not None:
        raise RuleError(*blocked)
    return g


def blocked_reasons(db: Session, actor: Actor, actions: list[Action], obj, relations: set[str]) -> dict[str, str]:
    """Actions the actor holds the right for but a business rule blocks now, with the reason, so the screen shows a
    disabled control with its reason (e.g. the Active switch of POL-2026 while its cycles are open, BR-35.8)."""
    out = {}
    for a in actions:
        g, blocked = evaluate(db, actor, a, obj, relations)
        if g is not None and blocked is not None:
            out[a.name] = blocked[1]
    return out
