"""Tables of the appraisal talk and files (INC-6, Data_Dictionary Feedback, KPI Attachment; design 02 §4).

- feedback: one row per comment or note. phase MY = comment Mid-Year (BR-16; kpi_code empty = comment chung);
  MY-SELF / MY-L1 = nhận xét when a side picks a level other than its suggestion at Mid-Year (DR-18, one row per KPI per
  side, rewritten while that side is a draft); YE-L1, YE-HR, YE-SELF come with INC-7 (physical_overrides enum_values).
  from_role = the role used when writing (Employee / L1 Manager / Campus HR / Corporate HR); on_behalf_of = the L1 who
  left when his backup writes (BR-45.2).
- kpi_attachment: files on a KPI per phase (MY / YE) and side (Employee / L1), BR-46. The file itself is kept in the
  database of the prototype (content), physical_overrides.yaml."""
import datetime as dt

from sqlalchemy import DateTime, ForeignKey, Integer, LargeBinary, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.data.db import Base


class Feedback(Base):
    __tablename__ = 'feedback'
    feedback_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    goal_sheet_id: Mapped[str] = mapped_column(String(20), ForeignKey('goal_sheet.goal_sheet_id', ondelete='CASCADE'),
                                               nullable=False, index=True)
    kpi_code: Mapped[str | None] = mapped_column(String(10), ForeignKey('kpi.kpi_code'))
    phase: Mapped[str] = mapped_column(String(8), nullable=False)
    from_emp_code: Mapped[str] = mapped_column(String(10), ForeignKey('employee.emp_code'), nullable=False)
    from_role: Mapped[str] = mapped_column(String(20), nullable=False)
    on_behalf_of: Mapped[str | None] = mapped_column(String(10), ForeignKey('employee.emp_code'))
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class KpiAttachment(Base):
    __tablename__ = 'kpi_attachment'
    attachment_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    goal_sheet_id: Mapped[str] = mapped_column(String(20), ForeignKey('goal_sheet.goal_sheet_id', ondelete='CASCADE'),
                                               nullable=False, index=True)
    kpi_code: Mapped[str] = mapped_column(String(10), ForeignKey('kpi.kpi_code'), nullable=False)
    phase: Mapped[str] = mapped_column(String(4), nullable=False)
    side: Mapped[str] = mapped_column(String(10), nullable=False)
    file_name: Mapped[str] = mapped_column(String(200), nullable=False)
    file_type: Mapped[str] = mapped_column(String(10), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    uploaded_by: Mapped[str] = mapped_column(String(10), ForeignKey('employee.emp_code'), nullable=False)
    uploaded_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    content: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
