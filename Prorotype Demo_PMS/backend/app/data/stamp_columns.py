"""Columns người / thời gian tạo và cập nhật (CR-015 mục 3, physical_overrides.yaml). Mixed into the tables of KRA, KPI,
template, chu kỳ and tài khoản; app.core.stamps fills them when a save succeeds. Plain codes, no foreign key: SYS
("Hệ thống") is not an employee."""
import datetime as dt
from zoneinfo import ZoneInfo

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

SYS = 'SYS'
SEED_BY = 'EMP-011'                                    # Data_Dictionary example of created_by (Corporate HR)
SEED_AT = dt.datetime(2025, 12, 15, 8, 0, tzinfo=ZoneInfo('Asia/Ho_Chi_Minh'))   # last seed day, before the demo start 01/01/2026


class Created:
    created_by: Mapped[str] = mapped_column(String(10), nullable=False)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class Updated:
    updated_by: Mapped[str] = mapped_column(String(10), nullable=False)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class Stamped(Created, Updated):
    pass


def seed_values() -> dict:
    """The four values of a row loaded from the xlsx."""
    return {'created_by': SEED_BY, 'created_at': SEED_AT, 'updated_by': SEED_BY, 'updated_at': SEED_AT}
