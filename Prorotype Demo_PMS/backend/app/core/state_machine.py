"""Status changes only along spec/statuses.yaml (plan 3.2, design 04 §1). Guards live in services (# BR-xx.y)."""
from sqlalchemy.orm import Session

from app.core import audit
from app.core.context import Actor
from app.core.errors import TransitionError
from app.core.spec import Transition, get_spec
from app.core.status_label import label

PSEUDO_START = '-'


def find(entity: str, current: str | None, event: str, to: str | None = None) -> Transition:
    cur = current or PSEUDO_START
    spec = get_spec()
    if entity not in spec.transitions:
        raise TransitionError(f'Entity "{entity}" không có trong statuses.yaml')
    hits = [t for t in spec.transitions[entity] if t.event == event and cur in t.sources and (to is None or t.to == to)]
    targets = {t.to for t in hits}
    if not hits:
        raise TransitionError(f'{entity}: không có bước chuyển "{event}" từ status "{label(cur)}"')
    if len(targets) > 1:
        raise TransitionError(f'{entity}: sự kiện "{event}" từ "{label(cur)}" có nhiều đích {sorted(label(x) for x in targets)}, cần chỉ rõ')
    return hits[0]


def roles_of(t: Transition) -> list[str]:
    """`actor` in statuses.yaml is one role, or several separated by commas ("CAHR, CHR": either may do it, DR-45)."""
    return [r.strip() for r in t.actor.split(',')]


def transition(db: Session, entity: str, obj, key: str, event: str, actor: Actor, actor_role: str,
               to: str | None = None, reason: str | None = None, on_behalf_of: str | None = None,
               resolved: str | None = None) -> str:
    """Move obj.status along the spec. actor_role is the role the actor uses for this action (CHR / CAHR / L1 / EMP / SYS).
    Pseudo targets: '(status trước khi gửi)' needs `resolved` = the real status to restore (written to obj and audit);
    '(xóa)' leaves the status alone (the service deletes) and is audited as such."""
    t = find(entity, getattr(obj, 'status', None), event, to)
    if actor_role not in roles_of(t):
        raise TransitionError(f'{entity}: "{event}" do {t.actor} làm, không phải {actor_role}')
    if actor_role == 'SYS':
        if not actor.is_system:
            raise TransitionError('Chỉ hệ thống (job, system task) được dùng actor SYS')
    elif actor.is_system or actor_role not in actor.roles:
        raise TransitionError(f'Người dùng không có role {actor_role}')
    before = getattr(obj, 'status', None)
    target = t.to
    if t.to.startswith('(') and t.to != '(xóa)':
        # the real status must be one the object could have come from (e.g. Withdraw -> a status before sending)
        back = {s for x in get_spec().transitions[entity] if x.to == before for s in x.sources if not s.startswith(('(', '-', '*'))}
        if not resolved or resolved not in back:
            raise TransitionError(f'{entity}: "{event}" cần status đích thật (một trong {sorted(label(x) for x in back)}) thay cho {t.to}')
        target = resolved
    if not target.startswith('('):
        obj.status = target
    audit.log(db, entity=entity, key=key, event=event, actor=actor, actor_role=actor_role, from_status=before,
              to_status=target, on_behalf_of=on_behalf_of, reason=reason)
    return target
