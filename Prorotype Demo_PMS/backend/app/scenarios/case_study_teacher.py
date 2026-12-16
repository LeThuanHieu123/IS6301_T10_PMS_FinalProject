"""CR-036 case-study "Teacher" (Giáo viên) scenarios (CS-GV-1 .. CS-GV-5, group='case_study', owner='CR-036').
Each stage replays earlier stages from reset-demo via real service calls wrapped in stamps.acting(db, actor):
  CS-GV-1  20/12/2026: HR builds 2027 Teacher catalogue (KRA-10, 6 KPIs, TPL-TCH v2 with 10 custom rubrics, POL-2027 Active).
  CS-GV-2  01/03/2027: Campus C01 opens CYC-2027, applies 7 templates, 19 employees submit goals.
  CS-GV-3  01/08/2027: Mid-Year 2027 completed; EMP-022 6.27 -> 3A, COM-06 48/60 tiết "Chưa đạt mốc giữa năm".
  CS-GV-4  01/12/2027: Year-End 2027 self + L1 with 8 PNG evidence files; EMP-022 self 7.68, L1 7.49, total 7.547 -> 2A.
  CS-GV-5  21/12/2027: C01 applies suggested normalization level (or NL-000) and publishes CYC-2027.
"""
import base64
import datetime as dt
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs, stamps
from app.core.auth import actor_for
from app.core.permissions import grants
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.seed.library_seed import BY
from app.data.template_tables import CampusTemplate, Template
from app.scenarios import midyear_steps, yearend_l1_steps, yearend_steps
from app.scenarios.case_study_data import (
    CAMPUS,
    CHR,
    CYCLE_CODE,
    MY_AUTO,
    MY_L1_BOXES,
    MY_MANUAL,
    MY_SELF_BOXES,
    NEW_KPIS,
    NEW_KRA,
    POLICY_CODE,
    REVOKE_REASON,
    TEACHER,
    TEMPLATE_NOTE,
    YE_AUTO,
    YE_L1_BOXES,
    YE_L1_FILES,
    YE_L1_MANUAL,
    YE_L1_NOTES,
    YE_SELF_BOXES,
    YE_SELF_FILES,
    YE_SELF_MANUAL,
    YE_SELF_NOTES,
    template_kras,
)
from app.scenarios.case_study_rubrics import RUBRICS
from app.scenarios.inc2_cycle import campus_hr
from app.scenarios.inc3_library import PUBLISHED_ON, SHEET
from app.scenarios.inc4_campus import actor_of
from app.scenarios.inc5_goal import submit_as_employee
from app.scenarios.inc8_norm import REASON_ALL
from app.scenarios.registry import Scenario, register
from app.scenarios.sample_image import timetable_png
from app.services.campus import apply as campus_apply
from app.services.cycle import activate as cycle_activate
from app.services.cycle import cycles
from app.services.goal import build
from app.services.library import kpis, kras
from app.services.midyear import attachments, rater
from app.services.normalization import apply as norm_apply
from app.services.normalization import board as norm_board
from app.services.normalization import calc as norm_calc
from app.services.normalization import publish as norm_publish
from app.services.policy import policies
from app.services.rating import progress
from app.services.template import content as tpl_content
from app.services.template import publish as tpl_publish
from app.services.template import rubric_edit, templates
from app.services.yearend import l1_rating as ye_l1_rating
from app.services.yearend import rating as ye_rating

D_B1 = dt.date(2026, 12, 20)
D_B2 = dt.date(2027, 3, 1)
D_B3 = dt.date(2027, 8, 1)
D_B4 = dt.date(2027, 12, 1)
D_B5 = dt.date(2027, 12, 21)


def _resolve(mapping: dict, codes: dict[str, str]) -> dict:
    return {codes.get(k, k): v for k, v in mapping.items()}


def _c01_sheets(db: Session) -> list[GoalSheet]:
    return db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == CYCLE_CODE).order_by(GoalSheet.emp_code)).all()


def _ye_rows(db: Session, gs: GoalSheet, manual: dict[str, Decimal], notes: dict[str, str], side: str) -> list[dict]:
    out = []
    attr = 'ye_self_achievement' if side == 'Employee' else 'ye_l1_achievement'
    for line in build.lines(db, gs):
        a = manual[line.kpi_code] if line.kpi_code in manual else getattr(line, attr)
        out.append({'kpi_code': line.kpi_code, 'achievement': a,
                    'level': progress.evaluate(line, 'YE', a)['suggested'], 'note': notes.get(line.kpi_code)})
    return out


def _upload_evidence(db: Session, actor, gs: GoalSheet, files: dict[str, str], side: str) -> None:
    png_b64 = base64.b64encode(timetable_png()).decode('ascii')
    for kpi_code, file_name in files.items():
        attachments.upload(db, actor, gs, kpi_code, side, file_name, png_b64, phase='YE')


def stage_b1(db: Session) -> dict[str, str]:
    """B1 (20/12/2026): Publish 7 seeded templates v1, create KRA-10 + 6 KPIs, update TPL-TCH to v2, enable POL-2027."""
    jobs.advance_to(db, PUBLISHED_ON)
    for c in SHEET:
        hr_pub = actor_of(db, c[BY])
        t = db.get(Template, c[0])
        with stamps.acting(db, hr_pub):
            tpl_publish.publish(db, hr_pub, grants(hr_pub, 'PM-05', 'A'), c[0], t.revision)

    jobs.advance_to(db, D_B1)
    hr = actor_of(db, CHR)
    g_kpi = grants(hr, 'PM-04', 'C') + grants(hr, 'PM-04', 'R')
    g_tpl = grants(hr, 'PM-05', 'A') + grants(hr, 'PM-06', 'X') + grants(hr, 'PM-08', 'U')
    codes: dict[str, str] = {}
    with stamps.acting(db, hr):
        kra10 = kras.create(db, hr, NEW_KRA)['kra_code']
        for sym, kra_ref, form in NEW_KPIS:
            created = kpis.create(db, hr, g_kpi, {**form, 'kra_code': kra10 if kra_ref == 'NEW' else kra_ref})
            kpis.activate(db, hr, g_kpi, created['kpi_code'])
            codes[sym] = created['kpi_code']
        t = db.get(Template, 'TPL-TCH')
        old = tpl_content.build(db, t)
        tpl_publish.revoke(db, hr, g_tpl, 'TPL-TCH', t.revision, REVOKE_REASON)
        templates.save(db, hr, g_tpl, 'TPL-TCH', {
            'template_name': t.template_name, 'description': TEMPLATE_NOTE,
            'designation_codes': old['designation_codes'], 'applicable_campus_codes': old['applicable_campus_codes'],
            'kras': template_kras(kra10, codes), 'revision': t.revision,
        })
        for key, levels in RUBRICS.items():
            rubric_edit.edit_one(db, hr, g_tpl, 'TPL-TCH', codes.get(key, key), t.revision, levels)
        tpl_publish.publish(db, hr, g_tpl, 'TPL-TCH', t.revision)
        policies.toggle(db, hr, POLICY_CODE, True)
    return codes


def step_b2(db: Session) -> None:
    """Incremental B2 after B1: C01 opens CYC-2027 (POL-2027), applies all 7 templates, 19 C01 employees submit goals."""
    jobs.advance_to(db, dt.date(2027, 1, 2))
    hr = actor_for(db, campus_hr(db, CAMPUS))
    found = grants(hr, 'PM-09', 'C')
    src = db.scalar(select(AppraisalCycle).where(AppraisalCycle.cycle_code == 'CYC-2025', AppraisalCycle.org_code == CAMPUS))
    with stamps.acting(db, hr):
        form = cycles.clone_preview(db, hr, found, src.id, 2027)
        new = cycles.create(db, hr, found, form)
        cycle_activate.activate(db, hr, found, new['id'])

    jobs.advance_to(db, dt.date(2027, 1, 14))
    cts = db.scalars(select(CampusTemplate).where(CampusTemplate.org_code == CAMPUS, CampusTemplate.cycle_id == new['id'])
                     .order_by(CampusTemplate.template_code)).all()
    with stamps.acting(db, hr):
        for ct in cts:
            campus_apply.apply(db, hr, ct, 'follow', ct.revision)

    for i, gs in enumerate(_c01_sheets(db)):
        jobs.advance_to(db, dt.date(2027, 2, 2) + dt.timedelta(days=i))
        submit_as_employee(db, gs)
    jobs.advance_to(db, D_B2)


def stage_b2(db: Session) -> dict[str, str]:
    codes = stage_b1(db)
    step_b2(db)
    return codes


def step_b3(db: Session, codes: dict[str, str]) -> None:
    """Incremental B3 after B2: Mid-Year 2027 completed for C01; EMP-022 6.27 -> 3A, COM-06 48/60 tiết."""
    jobs.advance_to(db, dt.date(2027, 6, 5))
    fixed_my = {(TEACHER, codes.get(k, k)): v for k, v in MY_AUTO.items()}
    midyear_steps.feed_all(db, fixed=fixed_my, cycle_code=CYCLE_CODE)

    sheets = _c01_sheets(db)
    my_typed = _resolve(MY_MANUAL, codes)
    by_day: dict[dt.date, list[GoalSheet]] = {}
    for i, gs in enumerate(sheets):
        by_day.setdefault(dt.date(2027, 6, 6) + dt.timedelta(days=i % 14), []).append(gs)
    for day in sorted(by_day):
        jobs.advance_to(db, day)
        for gs in by_day[day]:
            if gs.emp_code == TEACHER:
                midyear_steps.rate_self(db, gs, typed=my_typed, boxes=MY_SELF_BOXES)
            else:
                midyear_steps.rate_self(db, gs)

    for i, gs in enumerate(sheets):
        jobs.advance_to(db, dt.date(2027, 6, 22) + dt.timedelta(days=i))
        if gs.emp_code == TEACHER:
            midyear_steps.rate_l1(db, gs, typed=my_typed, boxes=MY_L1_BOXES)
        else:
            midyear_steps.rate_l1(db, gs)
    jobs.advance_to(db, D_B3)


def stage_b3(db: Session) -> dict[str, str]:
    codes = stage_b2(db)
    step_b3(db, codes)
    return codes


def step_b4(db: Session, codes: dict[str, str]) -> None:
    """Incremental B4 after B3: Year-End 2027 self + L1 with 8 PNG evidence files; EMP-022 total 7.547 -> 2A."""
    jobs.advance_to(db, dt.date(2027, 10, 5))
    fixed_ye = {(TEACHER, codes.get(k, k)): v for k, v in YE_AUTO.items()}
    yearend_steps.feed_all(db, fixed=fixed_ye, cycle_code=CYCLE_CODE)

    sheets = _c01_sheets(db)
    self_manual, l1_manual = _resolve(YE_SELF_MANUAL, codes), _resolve(YE_L1_MANUAL, codes)
    self_notes, l1_notes = _resolve(YE_SELF_NOTES, codes), _resolve(YE_L1_NOTES, codes)
    self_files, l1_files = _resolve(YE_SELF_FILES, codes), _resolve(YE_L1_FILES, codes)

    for i, gs in enumerate(sheets):
        jobs.advance_to(db, dt.date(2027, 10, 6) + dt.timedelta(days=i))
        if gs.emp_code == TEACHER:
            me = actor_of(db, TEACHER)
            with stamps.acting(db, me):
                _upload_evidence(db, me, gs, self_files, 'Employee')
                yearend_l1_steps.fill_summary(db, me, gs, 'Employee', YE_SELF_BOXES)
                ye_rating.submit(db, me, gs, gs.revision, _ye_rows(db, gs, self_manual, self_notes, 'Employee'))
        else:
            yearend_steps.rate_self(db, gs)

    for i, gs in enumerate(sheets):
        jobs.advance_to(db, dt.date(2027, 11, 5) + dt.timedelta(days=i))
        if gs.emp_code == TEACHER:
            who, _ = rater.rater_of(db, gs)
            l1 = actor_of(db, who)
            with stamps.acting(db, l1):
                _upload_evidence(db, l1, gs, l1_files, 'L1')
                yearend_l1_steps.fill_summary(db, l1, gs, 'L1', YE_L1_BOXES)
                ye_l1_rating.submit(db, l1, gs, gs.revision, _ye_rows(db, gs, l1_manual, l1_notes, 'L1'))
        else:
            yearend_l1_steps.rate_l1(db, gs)
    jobs.advance_to(db, D_B4)


def stage_b4(db: Session) -> dict[str, str]:
    codes = stage_b3(db)
    step_b4(db, codes)
    return codes


def step_b5(db: Session) -> None:
    """Incremental B5 after B4: C01 applies suggested normalization level (or NL-000) and publishes CYC-2027."""
    jobs.advance_to(db, D_B5)
    hr = actor_of(db, CHR)
    c = db.scalar(select(AppraisalCycle).where(AppraisalCycle.cycle_code == CYCLE_CODE, AppraisalCycle.org_code == CAMPUS))
    with stamps.acting(db, hr):
        s = norm_board.numbers(db, c)['suggested']
        norm_apply.apply_pool(db, hr, c, norm_calc.level_code_of(s) if s is not None else 'NL-000', REASON_ALL)
        norm_publish.publish(db, hr, c)


def stage_b5(db: Session) -> dict[str, str]:
    codes = stage_b4(db)
    step_b5(db)
    return codes


register(Scenario('CS-GV-1', 'B1 · HR thiết lập danh mục Giáo viên 2027 (KRA, KPI, rubric, template)',
                  D_B1, stage_b1, 'CR-036', group='case_study'))
register(Scenario('CS-GV-2', 'B2 · Mở chu kỳ 2027 campus C01, nhân viên nộp mục tiêu',
                  D_B2, stage_b2, 'CR-036', group='case_study'))
register(Scenario('CS-GV-3', 'B3 · Mid-Year 2027 hoàn tất (thầy Cao Minh Quân chưa đạt mốc bồi dưỡng)',
                  D_B3, stage_b3, 'CR-036', group='case_study'))
register(Scenario('CS-GV-4', 'B4 · Year-End 2027: tự đánh giá, L1 đánh giá có minh chứng',
                  D_B4, stage_b4, 'CR-036', group='case_study'))
register(Scenario('CS-GV-5', 'B5 · Chuẩn hóa và công bố kết quả 2027 campus C01',
                  D_B5, stage_b5, 'CR-036', group='case_study'))
