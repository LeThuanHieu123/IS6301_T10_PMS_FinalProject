"""SP5 self rating and SP6 L1 rating at Mid-Year (docx 4.7, 4.8; brief INC-06 AC-2, AC-3). One flow for both sides:

- Lưu nháp: each KPI line may carry the side's achievement, level and nhận xét; nothing is required yet. A number the
  person types himself sets the edited flag of his box, so the outside-system sync never overwrites it (BR-18.1).
  A level must be one still on in the rubric of the line (DR-27); numbers of a Percentage KPI are not negative.
- Submit: every KPI has an achievement and a level (BR-19.1 made like Year-End); a level other than the side's own
  suggestion needs a nhận xét (DR-18, DR-22); the five nhận xét tổng kết of the side are filled (decision 0031 B2). All
  gaps are told at once: the KPI codes and 'summary.<box>' keys (`check_complete`, also used by the two Year-End Submits,
  BR-47.5). Then the status moves (submit_my_self / submit_my_l1) and the side locks.
- Employee Submit: the L1 box of a Manual KPI is filled with the employee's number unless the L1 already typed his own
  (BR-18.2); the person rating is told (MY_SELF_SUBMITTED). L1 Submit: who really submitted is kept
  (my_l1_submitted_by: L1, backup or new L1, BR-45.2) and the employee is told (MY_L1_SUBMITTED, BR-32.5).
- A stale page (revision) is refused (DR-05)."""
from decimal import Decimal, InvalidOperation

from sqlalchemy.orm import Session

from app.core import actions, clock, state_machine
from app.core.context import Actor
from app.core.errors import RuleError
from app.data.goal_tables import GoalLine, GoalSheet
from app.services.goal import build
from app.services.goal.submit import check_revision
from app.services.midyear import my_actions, notes, rater, summary
from app.services.midyear.sides import Side
from app.services.notify.send import notify
from app.services.org.people import display_name
from app.services.rating import progress

ENTITY = 'Goal Sheet'
LIMIT = Decimal('1e10')


def _number(raw, line: GoalLine) -> tuple[Decimal | None, str | None]:
    if raw is None or raw == '':
        return None, None
    try:
        v = Decimal(str(raw))
    except InvalidOperation:
        return None, 'Achievement phải là số'
    if not v.is_finite() or abs(v) >= LIMIT or v.as_tuple().exponent < -4:
        return None, 'Achievement tối đa 4 chữ số thập phân'
    if line.progress_type == 'Percentage' and v < 0:
        return None, 'Achievement của KPI Percentage không âm'
    return v, None


def apply_rows(db: Session, actor: Actor, gs: GoalSheet, side: Side, rows: list[dict]) -> None:
    """Write the lines of one side (Lưu nháp; also the first step of Submit). Shared with Year-End (services/yearend)."""
    by_kpi = {x.kpi_code: x for x in build.lines(db, gs)}
    errors: dict[str, str] = {}
    acting = rater.acting_for(db, gs, actor.emp_code) if side.name == 'L1' else None
    for r in rows:
        line = by_kpi.get(r['kpi_code'])
        if line is None:
            errors[r['kpi_code']] = f'{gs.goal_sheet_id} không có KPI {r["kpi_code"]}'
            continue
        value, err = _number(r.get('achievement'), line)
        level = r.get('level') or None
        if err is None and level is not None and level not in progress.enabled_levels(line.rubric):
            err = f'Mức {level} đã tắt trong rubric của {line.kpi_code}: chọn mức khác (DR-27)'
        if err is None and len((r.get('note') or '').strip()) > notes.MAX_LEN:
            err = f'Nhận xét tối đa {notes.MAX_LEN} chữ'
        if err:
            errors[line.kpi_code] = err
            continue
        old = getattr(line, side.ach)
        if (old is None) != (value is None) or (old is not None and Decimal(old) != value):
            setattr(line, side.ach, value)
            setattr(line, side.edited, 'Y')
        setattr(line, side.level, level)
        notes.put(db, actor, gs, side.name, line.kpi_code, r.get('note'), acting, side.phase)
    if errors:
        raise RuleError('VALIDATION', 'Có KPI chưa hợp lệ: sửa các ô báo đỏ', errors)


def save(db: Session, actor: Actor, gs: GoalSheet, side: Side, rev: int | None, rows: list[dict]) -> None:
    check_revision(gs, rev)
    actions.ensure(db, actor, side.save, gs, my_actions.relations(db, actor, gs))
    apply_rows(db, actor, gs, side, rows)
    gs.revision += 1
    db.flush()


def missing(db: Session, gs: GoalSheet, side: Side) -> tuple[str | None, dict[str, str]]:
    """What still blocks a Submit of this side: (BR / DR code, {kpi_code: message})."""
    gaps, no_note = {}, {}
    written = notes.of_sheet(db, gs, side.name, side.phase)
    for line in build.lines(db, gs):
        ach, level = getattr(line, side.ach), getattr(line, side.level)
        if ach is None or level is None:
            gaps[line.kpi_code] = 'Nhập achievement và chọn mức trước khi Submit (BR-19.1)'
            continue
        hint = progress.evaluate(line, side.phase, ach)['suggested']
        if level != hint and line.kpi_code not in written:
            no_note[line.kpi_code] = f'Chọn {level} khác mức gợi ý {hint}: ghi nhận xét (DR-18)'
    if gaps:
        return 'BR-19.1', {**gaps, **no_note}
    return ('DR-18', no_note) if no_note else (None, {})


def check_complete(db: Session, gs: GoalSheet, side: Side) -> None:
    """Refuse a Submit while a KPI misses its number, level or nhận xét (BR-19.1, DR-18) or a nhận xét tổng kết of the side
    is empty (BR-47.1 Mid-Year, BR-47.5 Year-End), telling all at once: 'Chưa Submit được: 2 KPI và 3 nhận xét tổng kết
    cần bổ sung' (decision 0033 B4: the Tổng kết is counted in nhận xét)."""
    code, fields = missing(db, gs, side)
    empty = summary.gaps(db, gs, side.name, side.phase)
    if code or empty:
        what = ([f'{len(fields)} KPI'] if fields else []) + ([f'{len(empty)} nhận xét tổng kết'] if empty else [])
        rule = 'BR-47.5' if side.phase == 'YE' else 'BR-47.1'
        raise RuleError(code or rule, f'Chưa Submit được: {" và ".join(what)} cần bổ sung', {**fields, **empty})


def submit(db: Session, actor: Actor, gs: GoalSheet, side: Side, rev: int | None, rows: list[dict]) -> None:
    check_revision(gs, rev)
    actions.ensure(db, actor, side.submit, gs, my_actions.relations(db, actor, gs))
    apply_rows(db, actor, gs, side, rows)
    check_complete(db, gs, side)
    acting = rater.acting_for(db, gs, actor.emp_code) if side.name == 'L1' else None
    state_machine.transition(db, ENTITY, gs, gs.goal_sheet_id, side.event, actor, side.role, on_behalf_of=acting)
    setattr(gs, side.submitted_at, clock.now(db))
    if side.name == 'Employee':
        _prefill_l1(db, gs)
        who, _ = rater.rater_of(db, gs)
        notify(db, 'MY_SELF_SUBMITTED', [who] if who else [], {'nhân viên': display_name(db, gs.emp_code), 'chu kỳ': gs.cycle_code},
               f'/team-review/{gs.goal_sheet_id}')
    else:
        gs.my_l1_submitted_by = actor.emp_code
        notify(db, 'MY_L1_SUBMITTED', [gs.emp_code], {'chu kỳ': gs.cycle_code}, f'/my-review?cycle={gs.cycle_code}')
    gs.revision += 1
    db.flush()


def _prefill_l1(db: Session, gs: GoalSheet) -> None:
    """BR-18.2: Manual KPI → the L1 box starts with the employee's number, unless the L1 typed his own."""
    for line in build.lines(db, gs):
        if line.auto_rating != 'Y' and line.my_l1_ach_edited != 'Y':
            line.my_l1_achievement = line.my_self_achievement


def suggest(db: Session, actor: Actor, gs: GoalSheet, side: Side, kpi_code: str, raw) -> dict:
    """Progress and suggested level of a number being typed, not saved (frontend never computes, CLAUDE.md)."""
    actions.ensure(db, actor, side.save, gs, my_actions.relations(db, actor, gs))
    line = next((x for x in build.lines(db, gs) if x.kpi_code == kpi_code), None)
    if line is None:
        raise RuleError('VALIDATION', f'{gs.goal_sheet_id} không có KPI {kpi_code}')
    value, err = _number(raw, line)
    if err:
        raise RuleError('VALIDATION', err, {kpi_code: err})
    return progress.evaluate(line, side.phase, value)
