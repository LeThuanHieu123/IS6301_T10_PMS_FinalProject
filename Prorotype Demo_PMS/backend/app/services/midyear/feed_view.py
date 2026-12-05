"""Demo tools → Achievement giả lập (brief INC-06 screen 5): what the outside systems sent, and the KPI lines a number
can be written for (KPI with Auto Rating On, in a running cycle). Writing a number is the outside system's part
(design 04 §6: the only direct writes allowed besides the HRMS mock); copying it into the goal lines is sync.py."""
from decimal import Decimal, InvalidOperation

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFound, RuleError
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalLine, GoalSheet
from app.data.system_tables import AchievementFeed
from app.services.cycle.stage import RUNNING
from app.services.midyear import sync
from app.services.midyear.view_parts import at
from app.services.org.people import display_name

PHASES = {'MY': 'Mid-Year', 'YE': 'Year-End'}     # Year-End: INC-7a


def rows(db: Session) -> list[dict]:
    out = []
    for f in db.scalars(select(AchievementFeed).order_by(AchievementFeed.recorded_at.desc(), AchievementFeed.id.desc())):
        gs = db.get(GoalSheet, f.goal_sheet_id)
        out.append({'id': f.id, 'goal_sheet_id': f.goal_sheet_id, 'emp_code': gs.emp_code if gs else None,
                    'full_name': display_name(db, gs.emp_code) if gs else None, 'kpi_code': f.kpi_code,
                    'phase': PHASES.get(f.phase, f.phase), 'value': float(f.value), 'source': f.source,
                    'recorded_at': at(f.recorded_at), 'synced_at': at(f.synced_at)})
    return out


def targets(db: Session) -> list[dict]:
    """Goal sheets of running cycles with their Auto Rating KPIs (the drawer's Nhân viên / KPI pickers)."""
    q = (select(GoalSheet, GoalLine).join(GoalLine, GoalLine.goal_sheet_id == GoalSheet.goal_sheet_id)
         .join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id)
         .where(GoalLine.auto_rating == 'Y', AppraisalCycle.status.in_(RUNNING))
         .order_by(GoalSheet.goal_sheet_id, GoalLine.kra_order, GoalLine.kpi_order))
    out: dict[str, dict] = {}
    for gs, x in db.execute(q):
        row = out.setdefault(gs.goal_sheet_id, {'goal_sheet_id': gs.goal_sheet_id, 'emp_code': gs.emp_code,
                                                'full_name': display_name(db, gs.emp_code), 'kpis': []})
        row['kpis'].append({'kpi_code': x.kpi_code, 'kpi_name': x.kpi_name, 'unit': x.unit})
    return list(out.values())


def record(db: Session, gs_id: str, kpi_code: str, phase: str, raw) -> None:
    if phase not in PHASES:
        raise RuleError('VALIDATION', 'Đợt là Mid-Year hoặc Year-End', {'phase': 'Chọn Mid-Year hoặc Year-End'})
    gs = db.get(GoalSheet, gs_id)
    if gs is None:
        raise NotFound(f'Không có goal sheet {gs_id}')
    line = db.scalar(select(GoalLine).where(GoalLine.goal_sheet_id == gs_id, GoalLine.kpi_code == kpi_code))
    if line is None or line.auto_rating != 'Y':
        raise RuleError('VALIDATION', f'{kpi_code} không phải KPI Automation của {gs_id}', {'kpi_code': 'Chọn KPI Automation'})
    try:
        value = Decimal(str(raw))
    except InvalidOperation:
        raise RuleError('VALIDATION', 'Số không hợp lệ', {'value': 'Nhập một số'}) from None
    if not value.is_finite() or value.as_tuple().exponent < -4 or (line.progress_type == 'Percentage' and value < 0):
        raise RuleError('VALIDATION', 'Số không hợp lệ', {'value': 'Số không âm, tối đa 4 chữ số thập phân'})
    sync.record(db, gs, kpi_code, phase, value)
