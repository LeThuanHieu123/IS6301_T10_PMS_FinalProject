"""Which policy fields are locked now, and why (BR-35.6, BR-35.7, DR-16). A field locks as soon as ONE cycle that
fixed the policy reaches the stage that uses it (a policy shared by several campuses, DR-16):
  - year: always, set once at creation since the code holds it (BR-35.11, CR-009);
  - campus: a campus with such a cycle cannot be removed (adding is fine);
  - self ratio, extension days, L1 max date: a cycle went to Year-End;
  - lock days, resubmit days: a cycle started assigning goals (INC-5);
  - name, description: never."""
from sqlalchemy.orm import Session

from app.data.config_tables import AppraisalCycle, AppraisalPolicy
from app.services.cycle.stage import YEAR_END_OR_LATER, cycles_with_policy, goal_assignment_started, label

YEAR_END_FIELDS = ('self_weight', 'self_ext_max_days', 'l1_late_last_date')
GOAL_FIELDS = ('goal_lock_days', 'goal_resubmit_days')


def locked_fields(db: Session, p: AppraisalPolicy, cycles: list[AppraisalCycle] | None = None) -> dict[str, str]:
    cycles = cycles_with_policy(db, p.policy_code) if cycles is None else cycles
    out = {'appraisal_year': f'Năm đặt lúc tạo ({p.policy_code}); muốn năm khác thì clone (BR-35.11)'}
    ye = next((c for c in cycles if c.status in YEAR_END_OR_LATER), None)
    if ye:
        for f in YEAR_END_FIELDS:
            out[f] = f'Khóa: {label(ye)} đã sang Year-End (BR-35.7)'
    started = next((c for c in cycles if goal_assignment_started(db, c)), None)
    if started:
        for f in GOAL_FIELDS:
            out[f] = f'Khóa: {label(started)} đã bắt đầu giao mục tiêu (BR-35.10)'
    return out


def fixed_campuses(cycles: list[AppraisalCycle]) -> set[str]:
    """Campuses that cannot be removed from the policy (BR-35.7)."""
    return {c.org_code for c in cycles}


def lock_errors(db: Session, p: AppraisalPolicy, old: dict, new: dict) -> dict[str, str]:
    cycles = cycles_with_policy(db, p.policy_code)
    locked = locked_fields(db, p, cycles)
    e = {f: msg for f, msg in locked.items() if old.get(f) != new.get(f)}
    removed = sorted(fixed_campuses(cycles) - set(new.get('campuses') or []))
    if removed:
        e['campuses'] = f'Không bỏ được {", ".join(removed)}: campus đã có chu kỳ chốt policy này (BR-35.7)'
    return e
