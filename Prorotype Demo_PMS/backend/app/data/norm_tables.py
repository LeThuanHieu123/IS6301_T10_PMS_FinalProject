"""Tables of menu 4 Normalization (INC-8, brief INC-08 "INC-8" mục Dữ liệu; Data_Dictionary Guideline Distribution,
Normalization Record; physical_overrides.yaml extra_tables normalization_level, normalization_setting and extra column
normalization_record.cycle_id; CR-034 normalization_setting_snapshot). Shares are fractions (0.23 = 23%), percents of a level
too (-0.15 = -15%)."""
import datetime as dt
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.data.config_tables import JSONB_ANY
from app.data.db import Base


class NormalizationLevel(Base):
    """The 7 levels NL-M15 … NL-P15 of xlsx Normalization rows 5 - 11 (BR-23.1): fixed, Settings only shows them."""
    __tablename__ = 'normalization_level'
    level_code: Mapped[str] = mapped_column(String(8), primary_key=True)
    name: Mapped[str] = mapped_column(String(40), nullable=False)
    pct: Mapped[Decimal] = mapped_column(Numeric(6, 4), nullable=False, unique=True)
    sort: Mapped[int] = mapped_column(Integer, nullable=False)


class GuidelineDistribution(Base):
    """Bell curve chuẩn: standard share and tolerance of each rating level (BR-27.1; xlsx Normalization rows 16 - 25)."""
    __tablename__ = 'guideline_distribution'
    level_code: Mapped[str] = mapped_column(String(2), ForeignKey('rating_scale.level_code'), primary_key=True)
    standard_share: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)
    tolerance: Mapped[Decimal] = mapped_column(Numeric(5, 4), nullable=False)


class NormalizationSetting(Base):
    """One row: the minimum number of people of a pool for a suggested level (BR-25.2, default 5)."""
    __tablename__ = 'normalization_setting'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    min_pool_size: Mapped[int] = mapped_column(Integer, nullable=False, default=5)


class NormalizationRecord(Base):
    """One row per (cycle, scope, pool or person); a redo raises round_no and overwrites level and reason, every round is
    in the audit log (brief INC-08 Chỗ tự diễn giải). Status Draft → Applied → Confirmed (statuses.yaml)."""
    __tablename__ = 'normalization_record'
    __table_args__ = (UniqueConstraint('cycle_id', 'scope_type', 'pool_or_emp'),)
    norm_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    cycle_id: Mapped[int] = mapped_column(Integer, ForeignKey('appraisal_cycle.id'), nullable=False)
    cycle_code: Mapped[str] = mapped_column(String(12), nullable=False)
    scope_type: Mapped[str] = mapped_column(String(10), nullable=False)          # Pool / Employee
    pool_or_emp: Mapped[str] = mapped_column(String(12), nullable=False)          # C01 / EMP-022
    level_code: Mapped[str] = mapped_column(String(8), ForeignKey('normalization_level.level_code'), nullable=False)
    suggested_level: Mapped[str | None] = mapped_column(String(8))
    reason: Mapped[str] = mapped_column(String(500), nullable=False)
    round_no: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    applied_by: Mapped[str] = mapped_column(String(10), ForeignKey('employee.emp_code'), nullable=False)
    status: Mapped[str] = mapped_column(String(10), nullable=False)


class NormalizationSettingSnapshot(Base):
    """Bản lưu cài đặt chuẩn hóa of the cycle of one campus, written when it is published (BR-27.3; CR-034, decision 0036
    B4): the guideline of the 10 levels [{level_code, standard_share, tolerance}] as fraction strings (tolerance = mức lệch
    cho phép), the minimum people of a campus, when and by whom. A published cycle always reads its numbers from here, so
    editing the settings later never moves the bell curve of a year already published."""
    __tablename__ = 'normalization_setting_snapshot'
    cycle_id: Mapped[int] = mapped_column(Integer, ForeignKey('appraisal_cycle.id'), primary_key=True)
    guideline: Mapped[list] = mapped_column(JSONB_ANY, nullable=False)
    min_pool_size: Mapped[int] = mapped_column(Integer, nullable=False)
    saved_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    saved_by: Mapped[str] = mapped_column(String(10), ForeignKey('employee.emp_code'), nullable=False)
