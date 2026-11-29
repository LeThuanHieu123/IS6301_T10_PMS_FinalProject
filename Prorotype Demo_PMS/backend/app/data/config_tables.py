"""Tables of menu 8.1, 8.2, 8.4 (INC-2): Appraisal Policy, Appraisal Cycle, Notification Setting.
Columns exactly as spec/field_map.yaml (Data_Dictionary); extra tables / columns are listed in physical_overrides.yaml."""
import datetime as dt
from decimal import Decimal

from sqlalchemy import JSON, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.data.db import Base
from app.data.stamp_columns import Stamped

JSONB_ANY = JSON().with_variant(JSONB(), 'postgresql')


class AppraisalPolicy(Base):
    """Status lives in is_active (Y/N, Data_Dictionary); `status` maps it to Active / Inactive for the state machine."""
    __tablename__ = 'appraisal_policy'
    policy_code: Mapped[str] = mapped_column(String(12), primary_key=True)
    policy_name: Mapped[str] = mapped_column(String(80), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)            # Text(500): ≤ 500 letters with format (CR-015)
    appraisal_year: Mapped[int] = mapped_column(Integer, nullable=False)
    self_weight: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)        # % (30 = 30%)
    l1_weight: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)          # 100 - self_weight, computed on save
    self_ext_max_days: Mapped[int] = mapped_column(Integer, nullable=False)
    l1_late_last_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    goal_lock_days: Mapped[int] = mapped_column(Integer, nullable=False)
    goal_resubmit_days: Mapped[int] = mapped_column(Integer, nullable=False)
    cloned_from: Mapped[str | None] = mapped_column(String(12))                         # Text(12) (xlsx v13, CR-009)
    is_active: Mapped[str] = mapped_column(String(1), nullable=False, default='N')
    created_by: Mapped[str] = mapped_column(String(10), ForeignKey('employee.emp_code'), nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)   # prototype field (CR-015)
    updated_by: Mapped[str] = mapped_column(String(10), ForeignKey('employee.emp_code'), nullable=False)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    change_reason: Mapped[str] = mapped_column(Text, nullable=False)

    @property
    def status(self) -> str | None:
        if self.is_active is None:
            return None                      # not created yet (state machine start '-')
        return 'Active' if self.is_active == 'Y' else 'Inactive'

    @status.setter
    def status(self, value: str) -> None:
        self.is_active = 'Y' if value == 'Active' else 'N'


class AppraisalPolicyCampus(Base):
    """applicable_campus (Field List) as a join table."""
    __tablename__ = 'appraisal_policy_campus'
    policy_code: Mapped[str] = mapped_column(String(12), ForeignKey('appraisal_policy.policy_code', ondelete='CASCADE'), primary_key=True)
    org_code: Mapped[str] = mapped_column(String(12), ForeignKey('org_unit.org_code'), primary_key=True)


class AppraisalPolicyVersion(Base):
    """One row per save (BR-35.9): the full field values after the save, for the History tab (New / Old)."""
    __tablename__ = 'appraisal_policy_version'
    __table_args__ = (UniqueConstraint('policy_code', 'version'),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_code: Mapped[str] = mapped_column(String(12), ForeignKey('appraisal_policy.policy_code', ondelete='CASCADE'), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    values: Mapped[dict] = mapped_column(JSONB_ANY, nullable=False)
    change_reason: Mapped[str] = mapped_column(Text, nullable=False)
    saved_by: Mapped[str] = mapped_column(String(10), nullable=False)
    biz_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    biz_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class AppraisalCycle(Stamped, Base):
    """One cycle per campus (PK cycle_code + org_code in DD; surrogate id here, design 02 §2). Mô tả and người / thời gian
    tạo, cập nhật are prototype fields (CR-015)."""
    __tablename__ = 'appraisal_cycle'
    __table_args__ = (UniqueConstraint('cycle_code', 'org_code'),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    cycle_code: Mapped[str] = mapped_column(String(12), nullable=False)               # CYC-2026-02 (DR-44, xlsx v13)
    cycle_name: Mapped[str] = mapped_column(String(60), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)            # ≤ 1.000 letters with format
    org_code: Mapped[str] = mapped_column(String(12), ForeignKey('org_unit.org_code'), nullable=False)
    start_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    end_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    cloned_from: Mapped[str | None] = mapped_column(String(12))
    cloned_from_id: Mapped[int | None] = mapped_column(Integer, ForeignKey('appraisal_cycle.id'))
    appraisal_year: Mapped[int] = mapped_column(Integer, nullable=False)
    policy_code: Mapped[str | None] = mapped_column(String(12), ForeignKey('appraisal_policy.policy_code'))
    policy_fixed_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True))
    goal_deadline: Mapped[dt.date] = mapped_column(Date, nullable=False)
    my_start_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    goal_lock_date: Mapped[dt.date | None] = mapped_column(Date)
    my_self_due: Mapped[dt.date] = mapped_column(Date, nullable=False)
    my_l1_due: Mapped[dt.date] = mapped_column(Date, nullable=False)
    my_close_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    ye_start_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    ye_self_due: Mapped[dt.date] = mapped_column(Date, nullable=False)
    ye_l1_due: Mapped[dt.date] = mapped_column(Date, nullable=False)
    norm_start: Mapped[dt.date] = mapped_column(Date, nullable=False)
    publish_start: Mapped[dt.date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)


class NotificationSetting(Base):
    """Menu 8.4: one row per event_code of the catalogue (design 05, DR-33)."""
    __tablename__ = 'notification_setting'
    event_code: Mapped[str] = mapped_column(String(30), primary_key=True)
    enabled: Mapped[str] = mapped_column(String(1), nullable=False, default='Y')
    template: Mapped[str] = mapped_column(String(1000), nullable=False)
    offset_days: Mapped[list | None] = mapped_column(JSONB_ANY)       # reminders only; negative = before the due date
    recipients: Mapped[list] = mapped_column(JSONB_ANY, nullable=False)
    updated_by: Mapped[str] = mapped_column(String(10), ForeignKey('employee.emp_code'), nullable=False)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)   # prototype field (CR-015)
