"""Permission checks from spec/permissions.yaml (design 04 §5, G3 finding 3).

A user may hold several roles (e.g. L1 + Employee). There is no "widest role wins" rule:
  - grants(actor, pm, right)  -> every (role, grant) of the actor that has the right;
  - list screens filter rows with the OR of those grants' scopes (scope.employee_filter_any);
  - an action on ONE object picks the grant by the object's relation to the actor (pick):
      own record -> the Employee grant (scope self);
      direct report -> the L1 grant (scope team); same campus -> CAHR (scope campus); any -> CHR (scope all).
    For appraisal data of the actor himself (`own_appraisal=True`, e.g. his own goal sheet) only the Employee grant
    applies: no HR or L1 rights on one's own appraisal (DR-29, Q-14 decided 10/11/2026; BR-45.4 for backups).
Conditions written after the scope in a cell (e.g. "(tới khi Submit)") are enforced by the service.
"""
from dataclasses import dataclass

from fastapi import Depends

from app.core.auth import current_actor
from app.core.context import Actor
from app.core.errors import Forbidden
from app.core.spec import Grant, get_spec

ROLE_ORDER = ('EMP', 'L1', 'CAHR', 'CHR')      # only used to make results deterministic, never to choose a winner


@dataclass(frozen=True)
class Granted:
    actor: Actor
    role: str
    grant: Grant


def grants(actor: Actor, pm_id: str, right: str) -> list[Granted]:
    row = get_spec().permissions.get(pm_id)
    if row is None:
        raise Forbidden(pm_id, f'{pm_id} không có trong permissions.yaml')
    return [Granted(actor, r, row.grants[r]) for r in ROLE_ORDER
            if r in actor.roles and r in row.grants and right in row.grants[r].rights]


def require(pm_id: str, right: str):
    """FastAPI dependency: the actor must hold the right through at least one role. Returns all matching grants."""
    if pm_id not in get_spec().permissions:
        raise RuntimeError(f'Unknown permission row {pm_id}')     # fails at import time, not at request time

    def _dep(actor: Actor = Depends(current_actor)) -> list[Granted]:
        found = grants(actor, pm_id, right)
        if not found:
            raise Forbidden(pm_id, 'Bạn không có quyền thực hiện thao tác này')
        return found
    return _dep


def pick(found: list[Granted], relations: set[str], own_appraisal: bool = False) -> Granted | None:
    """Grant that applies to one object. `relations` = what the object is to the actor: subset of
    {'self', 'team', 'campus'} ('all' is always true); computed by scope.relations_to_employee."""
    rel = set(relations) | {'all'}
    if own_appraisal and 'self' in rel:
        return next((g for g in found if g.role == 'EMP' and g.grant.scope == 'self'), None)
    order = ('self', 'team', 'campus', 'all')        # closest relation first
    for scope in order:
        if scope in rel:
            g = next((g for g in found if g.grant.scope == scope), None)
            if g:
                return g
    return None


def require_on(found: list[Granted], relations: set[str], pm_id: str, own_appraisal: bool = False) -> Granted:
    g = pick(found, relations, own_appraisal)
    if g is None:
        raise Forbidden(pm_id, 'Đối tượng này ngoài phạm vi dữ liệu của bạn')
    return g
