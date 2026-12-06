"""The Year-End block of a goal sheet (brief INC-07 "INC-7a" screen 1, "INC-7b" screens 1 - 2), in the shape of the Mid-Year
block so menus 6, 5 and 3 reuse its parts (KRA / KPI tables, KPI drawer, Tổng kết), plus `phase`, `ye` (due dates, extension,
weights, 5B flag), `score` and `talk`. Filtered by core/visibility.py:
- self side: the employee always (draft too); others once he submitted; a goal sheet locked without a Submit shows 5B to
  others, never the draft (BR-34.2);
- L1 side: the person rating always (draft too); Campus HR / Corporate HR once the L1 submitted; the employee after publish
  (until then his L1 column says "Hiện sau khi công bố", BR-36.1, BR-36.7);
- score: once the L1 submitted, never to the employee (VIS-4); talk L1 ↔ HR: never to the employee (VIS-6);
- result: the levels by KRA and the total level of the sides shown (yearend/result.py; CR-030, decision 0033 C3).
No comments with the employee at Year-End (BR-37.1)."""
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
from app.services.normalization.final_view import final
from app.services.org.people import display_name
from app.services.rating import notice_lines, steps
from app.services.yearend import l1_rating, rating, result, scoring, talk, window, ye_actions
from app.services.yearend.sides import L1, SELF

PHASE = 'YE'


def _files(db: Session, gs: GoalSheet, kind: str, allowed: list[str]) -> dict[tuple[str | None, str], list[dict]]:
    """The Year-End files by (KPI, side) (KPI None = the Tổng kết tab) that this viewer may see (BR-46.4)."""
    out: dict[tuple[str | None, str], list[dict]] = {}
    for f in attachments.of_sheet(db, gs, PHASE):
        if attachments.readable(kind, gs, f):
            can = (SELF if f.side == 'Employee' else L1).file.name in allowed
            out.setdefault((f.kpi_code, f.side), []).append(file_view(db, f, can))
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
    see_l1 = visibility.can_see(kind, visibility.YE_L1, gs)
    n_self = notes.of_sheet(db, gs, 'Employee', PHASE) if see_self else {}
    n_l1 = notes.of_sheet(db, gs, 'L1', PHASE) if see_l1 else {}
    files = _files(db, gs, kind, allowed)
    lines = build.lines(db, gs)
    about = dict(db.execute(select(Kpi.kpi_code, Kpi.description).where(Kpi.kpi_code.in_([x.kpi_code for x in lines]))).all())
    about_kra = dict(db.execute(select(Kra.kra_code, Kra.description).where(Kra.kra_code.in_({x.kra_code for x in lines}))).all())
    kras: list[dict] = []
    done = {'self': 0, 'l1': 0}
    for x in lines:
        if not kras or kras[-1]['kra_code'] != x.kra_code:
            kras.append({'kra_code': x.kra_code, 'kra_name': x.kra_name, 'kra_weight': num(x.kra_weight),
                         'kra_description': about_kra.get(x.kra_code) or None, 'kpis': []})
        s = (side_view(db, x, SELF, n_self.get(x.kpi_code), files.get((x.kpi_code, 'Employee'), [])) if see_self
             else _five_b(x) if see_5b else None)
        lv = side_view(db, x, L1, n_l1.get(x.kpi_code), files.get((x.kpi_code, 'L1'), [])) if see_l1 else None
        done['self'] += bool(s and s['level'])
        done['l1'] += bool(lv and lv['level'])
        kras[-1]['kpis'].append({**kpi_head(db, x, about), 'self': s, 'l1': lv, 'bar': bar(s, lv), 'comments': [],
                                 'comment_count': 0})
    emp = db.get(Employee, gs.emp_code)
    d = db.get(Designation, emp.designation_code)
    today, last = clock.today(db), window.l1_last(db, c)
    rating_now = kind == 'L1' and gs.status not in visibility.YE_AFTER_L1
    line_kind, words = window.l1_notice(c, gs, today, last) if rating_now else window.notice(c, gs, today)
    shown = see_self or see_5b
    sent = rating.submitted_at(db, gs) if shown and gs.status in visibility.YE_AFTER_SELF and gs.self_missing != 'Y' else None
    l1_sent = l1_rating.submitted_at(db, gs) if see_l1 and gs.status in visibility.YE_AFTER_L1 else None
    talk_rows = talk.view(db, gs, actor.emp_code) if visibility.can_see(kind, visibility.YE_TALK, gs) else None
    fin = final(db, kind, gs)
    bar_lines = notice_lines.year_end(c, gs, today, last)
    return {
        'goal_sheet_id': gs.goal_sheet_id, 'emp_code': gs.emp_code, 'full_name': emp.full_name,
        'designation': d.name_en if d else emp.designation_code, 'org_code': gs.calibration_pool, 'cycle_code': gs.cycle_code,
        'cycle_name': c.cycle_name, 'cycle_status': c.status, 'status': gs.status, 'my_incomplete': gs.my_incomplete == 'Y',
        'l1': display_name(db, gs.l1_emp_code) if gs.l1_emp_code else None, 'rater': rater.rater_view(db, gs), 'viewer': kind,
        'dates': window.dates(c, gs), 'banner': words, 'banner_kind': line_kind,
        'steps': steps.year_end(c, gs, window.due(c, gs), last, sent, l1_sent),
        'notice_lines': bar_lines, 'notice_tone': notice_lines.tone(bar_lines),
        'self_side': {'visible': shown, 'submitted_at': at(sent)},
        'l1_side': {'visible': see_l1, 'submitted_at': at(l1_sent),
                    'submitted_by': display_name(db, gs.ye_l1_submitted_by) if gs.ye_l1_submitted_by and see_l1 else None},
        'kras': kras, 'comments': [],
        'summary': {'self': summary.side_view(db, gs, 'Employee', files.get((None, 'Employee'), []), PHASE) if see_self else None,
                    'l1': summary.side_view(db, gs, 'L1', files.get((None, 'L1'), []), PHASE) if see_l1 else None},
        'counts': {'kpis': sum(len(k['kpis']) for k in kras), 'self': done['self'] if shown else None,
                   'l1': done['l1'] if see_l1 else None, 'comments': 0, 'general': 0},
        'revision': gs.revision, 'allowed_actions': allowed, 'blocked': blocked,
        'phase': PHASE, 'ye': {**window.info(db, c, gs), 'l1_due': c.ye_l1_due.isoformat(), 'l1_last': last.isoformat(),
               'l1_missing': gs.l1_missing == 'Y'},
        'score': scoring.view(db, gs) if visibility.can_see(kind, visibility.YE_SCORE, gs) else None,
        'talk': talk_rows, 'final': fin, 'result': result.view(db, gs, lines, shown, see_l1, fin)}
