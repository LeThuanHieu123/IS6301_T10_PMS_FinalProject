"""Technical tables of the prototype (design 02 §4, spec/physical_overrides.yaml extra_tables). No business rule here."""
import datetime as dt
from decimal import Decimal

from sqlalchemy import Date, DateTime, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.data.db import Base


class SystemClock(Base):
    """One row: the system (demo) date. Only moves forward; going back = reset-demo (design 01 §3)."""
    __tablename__ = 'system_clock'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    today: Mapped[dt.date] = mapped_column(Date, nullable=False)


class JobRun(Base):
    """A daily job that ran for a given system date (idempotent runner, design 04 §7)."""
    __tablename__ = 'job_run'
    __table_args__ = (UniqueConstraint('job_code', 'run_date'),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_code: Mapped[str] = mapped_column(String(60), nullable=False)
    run_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    affected: Mapped[int] = mapped_column(Integer, default=0)
    real_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class AuditLog(Base):
    """Every status change and every 'on behalf of' action (BR-29.3, BR-45.2)."""
    __tablename__ = 'audit_log'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    entity: Mapped[str] = mapped_column(String(40), nullable=False)
    entity_key: Mapped[str] = mapped_column(String(80), nullable=False)
    event: Mapped[str] = mapped_column(String(60), nullable=False)
    from_status: Mapped[str | None] = mapped_column(String(40))
    to_status: Mapped[str | None] = mapped_column(String(40))
    actor_emp: Mapped[str | None] = mapped_column(String(10))       # None = System
    actor_role: Mapped[str] = mapped_column(String(10), nullable=False)
    on_behalf_of: Mapped[str | None] = mapped_column(String(10))
    reason: Mapped[str | None] = mapped_column(Text)
    biz_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    biz_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    real_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class Notification(Base):
    """In-app bell and send log (BR-32.1). No real e-mail."""
    __tablename__ = 'notification'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    recipient_emp: Mapped[str] = mapped_column(String(10), nullable=False, index=True)
    event_code: Mapped[str] = mapped_column(String(30), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(Text, default='')
    link: Mapped[str | None] = mapped_column(String(200))
    biz_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    biz_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    read_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True))


class AchievementFeed(Base):
    """Numbers sent by outside systems (LMS, CRM, helpdesk… mocked in Demo tools) for KPIs with Auto Rating On; the sync
    copies the latest number of each (goal sheet, KPI, phase) into the boxes of the goal line (BR-18.1, design 04 §6)."""
    __tablename__ = 'achievement_feed'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    goal_sheet_id: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    kpi_code: Mapped[str] = mapped_column(String(10), nullable=False)
    phase: Mapped[str] = mapped_column(String(4), nullable=False)          # MY / YE
    value: Mapped[Decimal] = mapped_column(Numeric(14, 4), nullable=False)
    source: Mapped[str] = mapped_column(String(60), nullable=False)        # Nguồn dữ liệu of the KPI (KPI_Library)
    recorded_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    synced_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True))


class HrmsChange(Base):
    """Log of changes received from the HRMS mock (Demo tools; BR-45)."""
    __tablename__ = 'hrms_change'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    changeset: Mapped[str] = mapped_column(String(60), nullable=False)
    emp_code: Mapped[str] = mapped_column(String(10), nullable=False)
    field: Mapped[str] = mapped_column(String(40), nullable=False)
    old_value: Mapped[str | None] = mapped_column(String(200))
    new_value: Mapped[str | None] = mapped_column(String(200))
    biz_date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    biz_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
