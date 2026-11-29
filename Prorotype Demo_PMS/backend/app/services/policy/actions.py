"""Buttons of menu 8.1 (PM-10): one Action per button, guarded by the BR that can block it now.
PM-10 has no separate right for delete; deleting an unused policy is part of managing it (U, TR delete_policy)."""
from sqlalchemy.orm import Session

from app.core.actions import Action
from app.core.context import Actor
from app.core.permissions import Granted
from app.data.config_tables import AppraisalPolicy
from app.services.cycle.stage import NOT_CLOSED, cycles_with_policy, label
from app.services.policy.fields import campuses_of
from app.services.policy.rules import duplicate_message, duplicates


def _on_guard(db: Session, actor: Actor, g: Granted, p: AppraisalPolicy):
    if p.is_active == 'Y':
        return 'TR', 'Policy đang Active'
    dups = duplicates(db, p.policy_code, p.appraisal_year, campuses_of(db, p.policy_code))
    return ('BR-35.3', duplicate_message(dups)) if dups else None


def _off_guard(db: Session, actor: Actor, g: Granted, p: AppraisalPolicy):
    if p.is_active != 'Y':
        return 'TR', 'Policy đang Inactive'
    open_cycles = [label(c) for c in cycles_with_policy(db, p.policy_code) if c.status in NOT_CLOSED and c.status != 'Draft']
    if open_cycles:
        return 'BR-35.8', f'Không tắt được: còn {len(open_cycles)} chu kỳ chưa Closed đã chốt policy này ({", ".join(open_cycles)})'
    return None


def _delete_guard(db: Session, actor: Actor, g: Granted, p: AppraisalPolicy):
    used = cycles_with_policy(db, p.policy_code)
    if used:
        return 'BR-35.8', f'Không xóa được: policy đã chốt vào {len(used)} chu kỳ ({label(used[0])}…)'
    return None


EDIT = Action('edit', 'PM-10', 'U')
CLONE = Action('clone', 'PM-10', 'C')
TOGGLE_ON = Action('toggle_on', 'PM-10', 'U', _on_guard)
TOGGLE_OFF = Action('toggle_off', 'PM-10', 'U', _off_guard)
DELETE = Action('delete', 'PM-10', 'U', _delete_guard)
ALL = [EDIT, CLONE, TOGGLE_ON, TOGGLE_OFF, DELETE]
