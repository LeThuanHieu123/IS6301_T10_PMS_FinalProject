"""Goal sheet detail (brief INC-05 screen 2): KRA and KPI with two-tier weights, target and attributes, the rubric of each
KPI, New / Old after a re-apply, whether the employee opened each rubric (shown to himself only, BR-15.1), the buttons
(allowed_actions / blocked) and History. Everything comes from the goal sheet's own lines (BR-39.1)."""
from sqlalchemy.orm import Session

from app.core import actions, audit, clock
from app.core.context import Actor
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalLine, GoalSheet
from app.data.org_tables import Employee
from app.services.goal import build, changes, goal_actions, list_view, reassign
from app.services.org.people import display_name
from app.services.template import view
from app.services.template.weights import effective

EVENT_LABEL = {'auto_assign_goal': 'Giao mục tiêu tự động', 'hrms_new_employee': 'Giao mục tiêu (nhân viên mới vào từ HRMS)',
               'create_account': 'Giao mục tiêu (tài khoản vừa tạo)', 'manual_reassign_goal': 'Giao lại thủ công',
               'submit_goal': 'Submit mục tiêu', 'reapply_template': 'Áp lại theo bản mới',
               'note_new_version': 'Ghi bản mới (mục tiêu không đổi)', 'delete_template': 'Template bị xóa',
               'submit_my_self': 'Submit tự đánh giá Mid-Year', 'submit_my_l1': 'Submit rating Mid-Year (L1)',
               'date_my_close': 'Đóng Mid-Year', 'submit_ye_self': 'Submit tự đánh giá Year-End',
               'extend_ye_self': 'Gia hạn tự đánh giá Year-End', 'date_self_due_passed': 'Hết hạn tự đánh giá Year-End (tính 5B)'}
SYS_SUBMIT = 'Hệ thống nộp thay'                  # goal_submitted_by = SYS at the Mid-Year close (BR-43.6)


def _submitter(db, emp_code: str | None) -> str | None:
    return None if not emp_code else SYS_SUBMIT if emp_code == 'SYS' else display_name(db, emp_code)


def _num(v) -> float | None:
    return None if v is None else float(v)


def _kpi(db: Session, x: GoalLine, owner: bool, change: dict | None) -> dict:
    old = (change or {}).get('old')
    return {'kpi_code': x.kpi_code, 'kpi_name': x.kpi_name, 'weight_in_kra': float(x.weight_in_kra),
            'effective_weight': float(effective(x.kra_weight, x.weight_in_kra)), 'target': float(x.target), 'unit': x.unit,
            'progress_type': x.progress_type, 'direction': x.direction, 'cumulative': x.cumulative, 'auto_rating': x.auto_rating,
            'rubric': view.rubric_levels(db, x.rubric), 'viewed': (x.rubric_viewed_at is not None) if owner else None,
            'change': None if change is None else {
                'kinds': change['kinds'],
                'old': None if old is None else {'kra_code': old['kra_code'], 'weight_in_kra': float(old['weight_in_kra']),
                                                 'target': float(old['target']), 'unit': old['unit'], 'progress_type': old['progress_type'],
                                                 'direction': old['direction'], 'cumulative': old['cumulative'],
                                                 'auto_rating': old['auto_rating'], 'rubric': view.rubric_levels(db, old['rubric'])}}}


def kras(db: Session, gs: GoalSheet, owner: bool) -> tuple[list[dict], dict]:
    ch = changes.of(db, gs)
    out: list[dict] = []
    for x in build.lines(db, gs):
        if not out or out[-1]['kra_code'] != x.kra_code:
            old_w = ch['kras'].get(x.kra_code)
            out.append({'kra_code': x.kra_code, 'kra_name': x.kra_name, 'kra_weight': float(x.kra_weight),
                        'old_kra_weight': _num(old_w) if x.kra_code in ch['kras'] else None,
                        'changed': x.kra_code in ch['kras'], 'kpis': []})
        out[-1]['kpis'].append(_kpi(db, x, owner, ch['kpis'].get(x.kpi_code)))
    return out, ch


def history(db: Session, gs: GoalSheet) -> list[dict]:
    return [{'at': a.biz_at.astimezone(clock.TZ).isoformat(timespec='minutes'), 'event': EVENT_LABEL.get(a.event, a.event),
             'by': display_name(db, a.actor_emp) + (f' (làm thay cho {display_name(db, a.on_behalf_of)})' if a.on_behalf_of else ''),
             'from_status': a.from_status, 'to_status': a.to_status, 'reason': a.reason}
            for a in audit.history(db, 'Goal Sheet', gs.goal_sheet_id)]


def detail(db: Session, actor: Actor, gs: GoalSheet) -> dict:
    owner = actor.emp_code == gs.emp_code
    rel = goal_actions.relations(db, actor, gs)
    k, ch = kras(db, gs, owner)
    kpis = [p for kra in k for p in kra['kpis']]
    c = db.get(AppraisalCycle, gs.cycle_id)
    emp = db.get(Employee, gs.emp_code)
    allowed = actions.allowed_actions(db, actor, goal_actions.SHEET_ALL, gs, rel)
    blocked = actions.blocked_reasons(db, actor, goal_actions.SHEET_ALL, gs, rel)
    return {**list_view.row(db, actor, gs), 'cycle_name': c.cycle_name, 'cycle_status': c.status, 'owner': owner,
            'reports_to': display_name(db, emp.reports_to) if emp.reports_to else None,
            'goal_due': gs.goal_due.isoformat() if gs.goal_due else None,
            'reapplied_at': gs.reapplied_at.isoformat() if gs.reapplied_at else None,
            'resubmit_due': gs.resubmit_due.isoformat() if gs.resubmit_due else None,
            'submitted_by': _submitter(db, gs.goal_submitted_by),
            'kras': k, 'removed_kpis': [{'kpi_code': x['kpi_code'], 'kpi_name': x['kpi_name'], 'kra_code': x['kra_code'],
                                          'weight_in_kra': float(x['weight_in_kra'])} for x in ch['removed_kpis']],
            'removed_kras': [{'kra_code': x['kra_code'], 'kra_name': x['kra_name'], 'kra_weight': float(x['kra_weight'])}
                             for x in ch['removed_kras']],
            'kra_count': len(k), 'kpi_count': len(kpis), 'viewed_count': sum(1 for p in kpis if p['viewed']) if owner else None,
            'changed_count': len(ch['kpis']) + len(ch['kras']) + len(ch['removed_kpis']),
            'choices': reassign.choices(db, gs) if ('reassign' in allowed or 'reassign' in blocked) and gs.status == 'Exception' else [],
            'revision': gs.revision, 'allowed_actions': allowed, 'blocked': blocked}
