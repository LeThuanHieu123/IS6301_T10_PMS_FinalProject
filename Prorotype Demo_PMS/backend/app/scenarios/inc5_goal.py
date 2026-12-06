"""INC-5 scenarios (start from reset-demo; real service calls with the right actor; decision 0020 B2):

S-GOAL2026     01/03/2026, after S-CAMPUS2026 (the 43 goal sheets were given on 14/01 when each campus pressed Apply
               at menu 2.2, no Exception; v19 decision 0022 B1, B6; v20 DR-52); 40 people submit between 02/02 and 27/02; EMP-022,
               EMP-031, EMP-032 are still Assigned on the deadline 28/02 (reminded on 25/02 and 28/02, CR-021).
               S-REQ2026 (INC-4) now runs after this one.
S-REAPPLY2026  15/03/2026 (TS-27.1, a branch, not on the main line): on 10/03 EMP-004 revokes TPL-NAS, adds words to
               the 3A description of OPS-01, publishes v2; on 15/03 Campus HR C01 (EMP-027) Applies (Theo hết) -> the 8
               TPL-NAS goal sheets of C01 are Assigned again, OPS-01 shows New / Old, Submit lại before 22/03/2026.
"""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs, stamps
from app.core.permissions import grants
from app.data.goal_tables import GoalSheet
from app.data.template_tables import Template
from app.scenarios.inc4_campus import actor_of, campus_2026
from app.scenarios.registry import Scenario, register
from app.services.campus import apply, state
from app.services.goal import build, submit
from app.services.template import content, publish, rubric_edit

FIRST_SUBMIT = dt.date(2026, 2, 2)
NOT_SUBMITTED = ('EMP-022', 'EMP-031', 'EMP-032')          # decision 0020 B2
OPS01_WORDS = ' trong SLA đã cam kết'


def submit_as_employee(db: Session, gs: GoalSheet) -> None:
    """The employee opens every rubric (BR-15.1) then submits."""
    me = actor_of(db, gs.emp_code)
    with stamps.acting(db, me):
        for line in build.lines(db, gs):
            submit.mark_viewed(db, me, gs, line.kpi_code)
        submit.submit(db, me, gs, gs.revision)


def goals_2026(db: Session, not_submitted: tuple[str, ...] = NOT_SUBMITTED) -> None:
    """`not_submitted`: people still Assigned at the deadline (decision 0020 B2; the INC-6 branch S-TS31 adds EMP-048)."""
    campus_2026(db)                                    # goal sheets given at the Applies of 14/01
    sheets = [gs for gs in db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026').order_by(GoalSheet.emp_code))
              if gs.emp_code not in not_submitted]
    by_day: dict[dt.date, list[GoalSheet]] = {}
    for i, gs in enumerate(sheets):
        by_day.setdefault(FIRST_SUBMIT + dt.timedelta(days=i % 26), []).append(gs)      # 02/02 .. 27/02
    for day in sorted(by_day):
        jobs.advance_to(db, day)
        for gs in by_day[day]:
            submit_as_employee(db, gs)


def nas_v2(db: Session) -> None:
    """TPL-NAS v2 (docx 5.2 E example): only the 3A description of OPS-01 changes."""
    hr = actor_of(db, 'EMP-004')                                         # Corporate HR who publishes (Template_Library)
    found =grants(hr, 'PM-06', 'X') + grants(hr, 'PM-05', 'A') + grants(hr, 'PM-08', 'U')
    with stamps.acting(db, hr):
        t = db.get(Template, 'TPL-NAS')
        publish.revoke(db, hr, found, 'TPL-NAS', t.revision, 'Sửa description rubric OPS-01')
        line = next(p for k in content.build(db, t)['kras'] for p in k['kpis'] if p['kpi_code'] == 'OPS-01')
        levels = [{'level_code': lv['level_code'], 'enabled': lv['enabled'] == 'Y', 'range_from': lv['range_from'],
                   'description': lv['description'] + (OPS01_WORDS if lv['level_code'] == '3A' else '')} for lv in line['rubric']]
        rubric_edit.edit_one(db, hr, found, 'TPL-NAS', 'OPS-01', t.revision, levels)
        publish.publish(db, hr, found, 'TPL-NAS', t.revision)


def reapply_2026(db: Session) -> None:
    goals_2026(db)
    jobs.advance_to(db, dt.date(2026, 3, 10))
    nas_v2(db)
    jobs.advance_to(db, dt.date(2026, 3, 15))
    hr = actor_of(db, 'EMP-027')
    ct = state.row(db, 'TPL-NAS', 'C01')
    with stamps.acting(db, hr):
        apply.apply(db, hr, ct, 'follow', ct.revision)


register(Scenario('S-GOAL2026', 'Goal sheet giao lúc campus Apply ở 2.2 ngày 14/01 (43 goal sheet), 40 nhân viên nộp mục tiêu tới 27/02; '
                  'còn EMP-022, EMP-031, EMP-032 chưa nộp, sau S-CAMPUS2026', dt.date(2026, 3, 1), goals_2026, 'INC-5'))
register(Scenario('S-REAPPLY2026', 'TS-27.1: TPL-NAS v2 (OPS-01), Campus HR C01 Apply ngày 15/03 → 8 goal sheet TPL-NAS của C01 '
                  'áp lại, hạn Submit lại 22/03/2026, sau S-GOAL2026', dt.date(2026, 3, 15), reapply_2026, 'INC-5'))
