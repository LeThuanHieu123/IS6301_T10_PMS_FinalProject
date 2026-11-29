"""Người / thời gian tạo và cập nhật of a row (CR-015 mục 3), shared by every list and detail (app.core.stamps)."""
from pydantic import BaseModel


class Stamp(BaseModel):
    by: str            # emp code; SYS = Hệ thống
    name: str
    at: str            # ISO time, minutes


class Stamps(BaseModel):
    created: Stamp | None = None
    updated: Stamp | None = None
