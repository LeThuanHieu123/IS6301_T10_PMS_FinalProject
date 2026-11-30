"""The Year-End block of a goal sheet (brief INC-07 "INC-7a" screen 1), in the shape of the Mid-Year block so menu 6 reuses
its parts (KRA / KPI tables, KPI drawer, Tổng kết), plus `phase` and `ye` (due dates, extension, weights, 5B flag).
Filtered by core/visibility.py: the employee always sees his side (draft too); others once he submitted; a goal sheet
locked without a Submit shows 5B to others, never the draft (BR-34.2). No comments at Year-End (BR-37.1). The L1 side is
null until INC-7b (the employee's L1 column says "Hiện sau khi công bố", BR-36.1, BR-36.7)."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions, clock, visibility
from app.core.context import Actor
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalLine, GoalSheet
from app.data.library_tables import Kpi, Kra
from app.data.org_tables import Designation, Employee
from app.services.goal import build
from app.services.midyear import attachments, my_actions, notes, rater, summary
from app.services.midyear.view_parts import at, bar, file_view, kpi_head, num, side_view
from app.services.org.people import display_name
from app.services.yearend import rating, window, ye_actions
from app.services.yearend.sides import SELF

PHASE = 'YE'


def _files(db: Session, gs: GoalSheet, kind: str, allowed: list[str]) -> dict[str | None, list[dict]]:
    """The employee's Year-End files by KPI (None = the Tổng kết tab) that this viewer may see (BR-46.4)."""
    out: dict[str | None, list[dict]] = {}
    for f in attachments.of_sheet(db, gs, PHASE):
        if f.side == 'Employee' and attachments.readable(kind, gs, f):
            out.setdefault(f.kpi_code, []).append(file_view(db, f, ye_actions.FILE_SELF.name in allowed))
    return out


def _five_b(line: GoalLine) -> dict:
    """What others see of a self rating locked without a Submit: 5B on the KPI, nothing of the draft (BR-34.2)."""
    return {'achievement': None, 'progress': None, 'suggested': None, 'milestone': None, 'fill': None,
            'level': line.ye_self_level, 'note': None, 'edited': False, 'files': []}


def block(db: Session, actor: Actor, gs: GoalSheet, kind: str) -> dict:
    c = db.get(AppraisalCycle, gs.cycle_id)
    rel = my_actions.relations(db, actor, gs)
    allowed = actions.allowed_actions(db, actor, ye_actions.ALL, gs, rel)
    blocked = actions.blocked_reasons(db, actor, ye_actions.ALL, gs, rel)
    see_self = visibility.can_see(kind, visibility.YE_SELF, gs)
    see_5b = visibility.can_see(kind, visibility.YE_SELF_5B, gs)
    written = notes.of_sheet(db, gs, 'Employee', PHASE) if see_self else {}
    files = _files(db, gs, kind, allowed)
    lines = build.lines(db, gs)
    about = dict(db.execute(select(Kpi.kpi_code, Kpi.description).where(Kpi.kpi_code.in_([x.kpi_code for x in lines]))).all())
    about_kra = dict(db.execute(select(Kra.kra_code, Kra.description).where(Kra.kra_code.in_({x.kra_code for x in lines}))).all())
    kras: list[dict] = []
    done = 0
    for x in lines:
        if not kras or kras[-1]['kra_code'] != x.kra_code:
            kras.append({'kra_code': x.kra_code, 'kra_name': x.kra_name, 'kra_weight': num(x.kra_weight),
                         'kra_description': about_kra.get(x.kra_code) or None, 'kpis': []})
        s = side_view(db, x, SELF, written.get(x.kpi_code), files.get(x.kpi_code, [])) if see_self else _five_b(x) if see_5b else None
        done += bool(s and s['level'])
        kras[-1]['kpis'].append({**kpi_head(db, x, about), 'self': s, 'l1': None, 'bar': bar(s, None), 'comments': [],
                                 'comment_count': 0})
    emp = db.get(Employee, gs.emp_code)
    d = db.get(Designation, emp.designation_code)
    line_kind, words = window.notice(c, gs, clock.today(db))
    shown = see_self or see_5b
    sent = rating.submitted_at(db, gs) if shown and gs.status in visibility.YE_AFTER_SELF and gs.self_missing != 'Y' else None
    return {
        'goal_sheet_id': gs.goal_sheet_id, 'emp_code': gs.emp_code, 'full_name': emp.full_name,
        'designation': d.name_en if d else emp.designation_code, 'org_code': gs.calibration_pool, 'cycle_code': gs.cycle_code,
        'cycle_name': c.cycle_name, 'cycle_status': c.status, 'status': gs.status, 'my_incomplete': gs.my_incomplete == 'Y',
        'l1': display_name(db, gs.l1_emp_code) if gs.l1_emp_code else None, 'rater': rater.rater_view(db, gs), 'viewer': kind,
        'dates': window.dates(c, gs), 'banner': words, 'banner_kind': line_kind,
        'self_side': {'visible': shown, 'submitted_at': at(sent)},
        'l1_side': {'visible': False, 'submitted_at': None},
        'kras': kras, 'comments': [],
        'summary': {'self': summary.side_view(db, gs, 'Employee', files.get(None, []), PHASE) if see_self else None, 'l1': None},
        'counts': {'kpis': sum(len(k['kpis']) for k in kras), 'self': done if shown else None, 'l1': None, 'comments': 0, 'general': 0},
        'revision': gs.revision, 'allowed_actions': allowed, 'blocked': blocked,
        'phase': PHASE, 'ye': window.info(db, c, gs)}
