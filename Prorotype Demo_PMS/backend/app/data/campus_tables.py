"""Tables of the bản campus (INC-4, design 02 §3): the bản đang dùng of a campus as frozen snapshots, and the requests
a campus sends for approval (Data_Dictionary Campus Request; extra columns in physical_overrides.yaml)."""
import datetime as dt

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.data.db import Base
from app.data.stamp_columns import Created, Stamped
from app.data.template_tables import JSONB_ANY


class CampusSnapshot(Created, Base):
    """Bản đang dùng of one template at one campus = bản gốc version base_version + the approved campus part (BR-40.2),
    the full content (same shape as template_version.content). A new row each time it changes (Apply, approval); never
    changed afterwards, so goal sheets (INC-5) can point at it."""
    __tablename__ = 'campus_snapshot'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    template_code: Mapped[str] = mapped_column(String(10), ForeignKey('template.template_code', ondelete='CASCADE'), nullable=False)
    org_code: Mapped[str] = mapped_column(String(12), ForeignKey('org_unit.org_code'), nullable=False)
    base_version: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[dict] = mapped_column(JSONB_ANY, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)


class CampusRequest(Stamped, Base):
    """One request = one Send for Approval (REQ-<n>, DR-44). status = Waiting Approval / Approved / Rejected / Withdrawn
    (statuses.yaml Campus Request, v18 BR-41.1); change_lines are the items
    where the proposal differs from the bản gốc (New / Old), each with its own reject reason (BR-11.1); proposal is the
    full content that becomes the bản đang dùng when approved (BR-10.3)."""
    __tablename__ = 'campus_request'
    req_code: Mapped[str] = mapped_column(String(10), primary_key=True)
    template_code: Mapped[str] = mapped_column(String(10), ForeignKey('template.template_code', ondelete='CASCADE'), nullable=False)
    org_code: Mapped[str] = mapped_column(String(12), ForeignKey('org_unit.org_code'), nullable=False)
    cycle_id: Mapped[int] = mapped_column(Integer, ForeignKey('appraisal_cycle.id'), nullable=False)   # v19: per cycle
    base_version: Mapped[int] = mapped_column(Integer, nullable=False)
    change_lines: Mapped[list] = mapped_column(JSONB_ANY, nullable=False)
    proposal: Mapped[dict] = mapped_column(JSONB_ANY, nullable=False)
    note: Mapped[str | None] = mapped_column(Text)                    # Ghi chú of the Campus HR (CR-015), ≤ 1.000 letters
    requested_by: Mapped[str] = mapped_column(String(10), ForeignKey('employee.emp_code'), nullable=False)
    requested_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status_before: Mapped[str] = mapped_column(String(20), nullable=False)   # campus status when sent (BR-41.3)
    status: Mapped[str] = mapped_column(String(20), nullable=False)       # set by the state machine (Campus Request)
    reviewed_by: Mapped[str | None] = mapped_column(String(10))       # Corporate HR, or SYS (Hệ thống)
    reviewed_at: Mapped[dt.datetime | None] = mapped_column(DateTime(timezone=True))
    review_comment: Mapped[str | None] = mapped_column(Text)
