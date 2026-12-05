"""Tables of menu 3 (INC-5, design 02 §2, §3): one goal sheet per employee per cycle, one goal line per KPI copied from
the bản đang dùng of the campus at assignment (BR-39.1). Columns as spec/field_map.yaml (the Mid-Year, Year-End and
normalization columns stay empty until INC-6 .. INC-8); extra columns are listed in physical_overrides.yaml."""
import datetime as dt
from decimal import Decimal

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.data.db import Base
from app.data.stamp_columns import Stamped
from app.data.template_tables import JSONB_ANY


class GoalSheet(Stamped, Base):
    """GS-<year>-<number of the employee code> (DR-44). template_code / source_version stay empty for an Exception
    (exception_reason no_template / multiple_templates, BR-14). source_snapshot_id = the campus_snapshot the lines came
    from; previous_snapshot_id = the one before the last re-apply (New / Old, BR-39.4). revision counts the changes of
    the row so a stale Submit is refused (DR-05). goal_due = reminder deadline for Submit (BR-13.2)."""
    __tablename__ = 'goal_sheet'
    __table_args__ = (UniqueConstraint('cycle_id', 'emp_code'),)
    goal_sheet_id: Mapped[str] = mapped_column(String(20), primary_key=True)
    cycle_id: Mapped[int] = mapped_column(Integer, ForeignKey('appraisal_cycle.id'), nullable=False)
    cycle_code: Mapped[str] = mapped_column(String(12), nullable=False)
    emp_code: Mapped[str] = mapped_column(String(10), ForeignKey('employee.emp_code'), nullable=False)
    template_code: Mapped[str | None] = mapped_column(String(10), ForeignKey('template.template_code'))
    l1_emp_code: Mapped[str | None] = mapped_column(String(10), ForeignKey('employee.emp_code'))    # Reports To (BR-29.2)
    calibration_pool: Mapped[str] = mapped_column(String(12), ForeignKey('org_unit.org_code'), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    source_version: Mapped[str | None] = mapped_column(String(30))
    source_snapshot_id: Mapped[int | None] = mapped_column(Integer, ForeignKey('campus_snapshot.id'))
    previous_snapshot_id: Mapped[int | None] = mapped_column(Integer, ForeignKey('campus_snapshot.id'))
    exception_reason: Mapped[str | None] = mapped_column(String(20))
    goal_due: Mapped[dt.date | None] = mapped_column(Date)
    goal_submitted_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True))
    goal_submitted_by: Mapped[str | None] = mapped_column(String(10))           # emp_code, or SYS (BR-43.6, INC-6)
    reapplied_at: Mapped[dt.date | None] = mapped_column(Date)
    resubmit_due: Mapped[dt.date | None] = mapped_column(Date)
    revision: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    self_due_date: Mapped[dt.date | None] = mapped_column(Date)
    self_ext_reason: Mapped[str | None] = mapped_column(Text)
    self_ext_by: Mapped[str | None] = mapped_column(String(10))
    self_missing: Mapped[str] = mapped_column(String(1), nullable=False, default='N')
    my_incomplete: Mapped[str] = mapped_column(String(1), nullable=False, default='N')
    l1_missing: Mapped[str] = mapped_column(String(1), nullable=False, default='N')
    my_l1_submitted_by: Mapped[str | None] = mapped_column(String(10))
    my_self_submitted_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True))   # INC-6 (ADR-10)
    my_l1_submitted_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True))
    ye_l1_submitted_by: Mapped[str | None] = mapped_column(String(10))
    ye_self_score: Mapped[Decimal | None] = mapped_column(Numeric(12, 6))
    ye_l1_score: Mapped[Decimal | None] = mapped_column(Numeric(12, 6))
    pre_norm_score: Mapped[Decimal | None] = mapped_column(Numeric(12, 6))
    pre_norm_level: Mapped[str | None] = mapped_column(String(2))
    norm_pct: Mapped[Decimal | None] = mapped_column(Numeric(6, 4))
    final_score: Mapped[Decimal | None] = mapped_column(Numeric(12, 6))
    final_level: Mapped[str | None] = mapped_column(String(2))
    published_date: Mapped[dt.date | None] = mapped_column(Date)


class GoalLine(Base):
    """One KPI of a goal sheet, a copy of the bản đang dùng at assignment: weights, target, KPI attributes and the
    10-level rubric [{level_code, enabled, range_from, range_to, description}] (BR-39.1; never read back from the library).
    rubric_viewed_at = when the employee himself opened the rubric (BR-15.1). A line with KRA or KPI weight 0% is never
    given (BR-02.5, DR-10): the database refuses it, whatever the path (decision 0032 F1)."""
    __tablename__ = 'goal_line'
    __table_args__ = (CheckConstraint('kra_weight > 0 AND weight_in_kra > 0', name='ck_goal_line_weight_above_zero'),)
    goal_sheet_id: Mapped[str] = mapped_column(String(20), ForeignKey('goal_sheet.goal_sheet_id', ondelete='CASCADE'), primary_key=True)
    kpi_code: Mapped[str] = mapped_column(String(10), ForeignKey('kpi.kpi_code'), primary_key=True)
    kra_code: Mapped[str] = mapped_column(String(10), ForeignKey('kra.kra_code'), nullable=False)
    kra_name: Mapped[str] = mapped_column(String(100), nullable=False)
    kpi_name: Mapped[str] = mapped_column(String(100), nullable=False)
    kra_order: Mapped[int] = mapped_column(Integer, nullable=False)
    kpi_order: Mapped[int] = mapped_column(Integer, nullable=False)
    kra_weight: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    weight_in_kra: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    target: Mapped[Decimal] = mapped_column(Numeric(14, 4), nullable=False)
    unit: Mapped[str | None] = mapped_column(String(20))
    progress_type: Mapped[str] = mapped_column(String(12), nullable=False)
    direction: Mapped[str] = mapped_column(String(8), nullable=False)
    cumulative: Mapped[str] = mapped_column(String(1), nullable=False, default='N')
    auto_rating: Mapped[str] = mapped_column(String(1), nullable=False)
    rubric: Mapped[list] = mapped_column(JSONB_ANY, nullable=False)
    rubric_viewed_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True))
    my_self_achievement: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    my_l1_achievement: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    ye_self_achievement: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    ye_l1_achievement: Mapped[Decimal | None] = mapped_column(Numeric(14, 4))
    my_self_ach_edited: Mapped[str] = mapped_column(String(1), nullable=False, default='N')
    my_l1_ach_edited: Mapped[str] = mapped_column(String(1), nullable=False, default='N')
    ye_self_ach_edited: Mapped[str] = mapped_column(String(1), nullable=False, default='N')
    ye_l1_ach_edited: Mapped[str] = mapped_column(String(1), nullable=False, default='N')
    my_self_level: Mapped[str | None] = mapped_column(String(2))
    my_l1_level: Mapped[str | None] = mapped_column(String(2))
    ye_self_level: Mapped[str | None] = mapped_column(String(2))
    ye_l1_level: Mapped[str | None] = mapped_column(String(2))
    ye_kpi_score: Mapped[Decimal | None] = mapped_column(Numeric(12, 6))
