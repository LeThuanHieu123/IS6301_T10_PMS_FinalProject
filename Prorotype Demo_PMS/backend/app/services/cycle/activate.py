"""Activate a cycle (Draft -> Active; Campus HR of the campus or Corporate HR, DR-45):
 fix the Active policy of campus + year into the cycle (BR-35.5).

No Active policy for campus + year: activation is refused and Corporate HR is told (CYCLE_NO_POLICY, TS-21.2).
Lock date on or before the goal deadline: activation goes on, with a warning to Campus HR (DR-02).
Then every Published template applied to the campus becomes New in the cycle, carrying the bản đang dùng of the cycle
before (v19, BR-40.7, decision 0022 B2; campus/rows.py).
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, clock, state_machine
from app.core.context import Actor
from app.core.errors import RuleError
from app.core.permissions import Granted
from app.data.config_tables import AppraisalPolicy, AppraisalPolicyCampus
from app.data.org_tables import Employee
from app.services.access.hr_people import corporate_hr_for_campus
from app.services.cycle import cycles, milestones
from app.services.notify.send import notify


def active_policy_for(db: Session, org_code: str, year: int) -> AppraisalPolicy | None:
    """BR-35.3 guarantees at most one."""
    return db.scalar(select(AppraisalPolicy).join(AppraisalPolicyCampus, AppraisalPolicyCampus.policy_code == AppraisalPolicy.policy_code)
                     .where(AppraisalPolicy.is_active == 'Y', AppraisalPolicy.appraisal_year == year,
                            AppraisalPolicyCampus.org_code == org_code))


ROLE_LABEL = {'CHR': 'Corporate HR', 'CAHR': 'Campus HR'}


class ActivationRefused(RuleError):
    """Raised after the notification is written, so the API must keep (commit) it although the activation fails."""


def activate(db: Session, actor: Actor, found: list[Granted], cycle_id: int) -> dict:
    c = cycles.get(db, actor, found, cycle_id)
    actions.ensure(db, actor, cycles.ACTIVATE, c, cycles.relations(db, actor, c.org_code))
    p = active_policy_for(db, c.org_code, c.appraisal_year)
    if p is None:                                                                   # BR-35.5, TS-21.2
        who = db.get(Employee, actor.emp_code)
        sent = notify(db, 'CYCLE_NO_POLICY', corporate_hr_for_campus(db, c.org_code),
                      {'chu kỳ': c.cycle_code, 'campus': c.org_code, 'năm': str(c.appraisal_year),
                       'người làm': f'{ROLE_LABEL[cycles.acting_role(found)]} {who.full_name}'}, link='/config/policy')
        tail = ' Đã báo Corporate HR.' if sent else ''
        raise ActivationRefused('BR-35.5', f'Chưa có Appraisal Policy Active cho {c.org_code} năm {c.appraisal_year}: '
                                           f'không kích hoạt được.{tail}')
    state_machine.transition(db, cycles.ENTITY, c, cycles.key(c), 'activate_cycle', actor, cycles.acting_role(found),
                             reason=f'Chốt {p.policy_code}')
    c.policy_code, c.policy_fixed_at = p.policy_code, clock.now(db)
    milestones.refresh_lock_date(c, p)                                              # BR-39.3
    db.flush()
    from app.services.campus import rows  # templates at the campus follow the cycle, not the other way round
    rows.on_activate(db, c)
    return cycles.detail(db, actor, found, cycle_id)
