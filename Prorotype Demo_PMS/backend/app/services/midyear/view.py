"""The Mid-Year block of a goal sheet (brief INC-06 screen 4), shared by menu 6 (employee), menu 5 (person rating) and
menu 3 (tab Mid-Year). Everything is filtered by core/visibility.py from the viewer kind (role of the read grant):
a side the viewer may not see yet comes as null (the employee's L1 column then shows "Hiện sau khi công bố", BR-36.7).
Progress, suggested level and the bar are computed here (BR-17), never in the frontend."""
from sqlalchemy.orm import Session

from app.core import actions, clock, visibility
from app.core.context import Actor
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Designation, Employee
from app.services.goal import build
from app.services.midyear import attachments, comments, my_actions, notes, rater, window
from app.services.midyear.sides import L1, SELF
from app.services.midyear.view_parts import at, bar, comment_view, file_view, num, side_view
from app.services.org.people import display_name
from app.services.rating import progress
from app.services.template import view as tview
from app.services.template.weights import effective


def _files(db: Session, gs: GoalSheet, kind: str, allowed: list[str]) -> dict[tuple[str, str], list[dict]]:
    out: dict[tuple[str, str], list[dict]] = {}
    for f in attachments.of_sheet(db, gs):
        if attachments.readable(kind, gs, f):
            can = (my_actions.FILE_SELF.name if f.side == 'Employee' else my_actions.FILE_L1.name) in allowed
            out.setdefault((f.kpi_code, f.side), []).append(file_view(db, f, can))
    return out


def block(db: Session, actor: Actor, gs: GoalSheet, kind: str) -> dict:
    c = db.get(AppraisalCycle, gs.cycle_id)
    rel = my_actions.relations(db, actor, gs)
    allowed = actions.allowed_actions(db, actor, my_actions.ALL, gs, rel)
    blocked = actions.blocked_reasons(db, actor, my_actions.ALL, gs, rel)
    see_self = visibility.can_see(kind, visibility.MY_SELF, gs)
    see_l1 = visibility.can_see(kind, visibility.MY_L1, gs)
    n_self = notes.of_sheet(db, gs, 'Employee') if see_self else {}
    n_l1 = notes.of_sheet(db, gs, 'L1') if see_l1 else {}
    files = _files(db, gs, kind, allowed)
    talk = [comment_view(db, f, actor.emp_code) for f in comments.of_sheet(db, gs)]
    kras: list[dict] = []
    done = {'self': 0, 'l1': 0}
    for x in build.lines(db, gs):
        if not kras or kras[-1]['kra_code'] != x.kra_code:
            kras.append({'kra_code': x.kra_code, 'kra_name': x.kra_name, 'kra_weight': num(x.kra_weight), 'kpis': []})
        s = side_view(db, x, SELF, n_self.get(x.kpi_code), files.get((x.kpi_code, 'Employee'), [])) if see_self else None
        lv = side_view(db, x, L1, n_l1.get(x.kpi_code), files.get((x.kpi_code, 'L1'), [])) if see_l1 else None
        done['self'] += bool(s and s['level'])
        done['l1'] += bool(lv and lv['level'])
        kras[-1]['kpis'].append({
            'kpi_code': x.kpi_code, 'kpi_name': x.kpi_name, 'weight_in_kra': num(x.weight_in_kra),
            'effective_weight': float(effective(x.kra_weight, x.weight_in_kra)), 'target': num(x.target), 'unit': x.unit,
            'progress_type': x.progress_type, 'direction': x.direction, 'cumulative': x.cumulative, 'auto_rating': x.auto_rating,
            'levels': progress.enabled_levels(x.rubric), 'rubric': tview.rubric_levels(db, x.rubric),
            'self': s, 'l1': lv, 'bar': bar(s, lv), 'comments': [t for t in talk if t['kpi_code'] == x.kpi_code]})
    emp = db.get(Employee, gs.emp_code)
    d = db.get(Designation, emp.designation_code)
    total = sum(len(k['kpis']) for k in kras)
    return {
        'goal_sheet_id': gs.goal_sheet_id, 'emp_code': gs.emp_code, 'full_name': emp.full_name,
        'designation': d.name_en if d else emp.designation_code, 'org_code': gs.calibration_pool, 'cycle_code': gs.cycle_code,
        'cycle_name': c.cycle_name, 'cycle_status': c.status, 'status': gs.status, 'my_incomplete': gs.my_incomplete == 'Y',
        'l1': display_name(db, gs.l1_emp_code) if gs.l1_emp_code else None, 'rater': rater.rater_view(db, gs), 'viewer': kind,
        'dates': window.dates(c), 'banner': window.banner(c, gs, clock.today(db)),
        'self_side': {'visible': see_self, 'submitted_at': at(gs.my_self_submitted_at)},
        'l1_side': {'visible': see_l1, 'submitted_at': at(gs.my_l1_submitted_at),
                    'submitted_by': display_name(db, gs.my_l1_submitted_by) if gs.my_l1_submitted_by and see_l1 else None},
        'kras': kras, 'comments': [t for t in talk if t['kpi_code'] is None],
        'counts': {'kpis': total, 'self': done['self'] if see_self else None, 'l1': done['l1'] if see_l1 else None,
                   'comments': len(talk)},
        'revision': gs.revision, 'allowed_actions': allowed, 'blocked': blocked}
