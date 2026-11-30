"""Shapes of the Year-End API (INC-7a, brief INC-07 "INC-7a"): the block is the Mid-Year block plus `phase` and `ye`, so the
page reuses the Mid-Year parts; the extension of menu 3."""
from pydantic import BaseModel

from app.api.midyear_models import MidYear, Strict


class YearEndInfo(BaseModel):
    self_due: str                               # the person's due date (extended or 31/10, BR-34.1)
    base_due: str                               # the date of the cycle (31/10)
    last_due: str                               # latest date an extension may reach (06/11/2026, DR-30)
    extended: bool
    ext_reason: str | None
    ext_by: str | None
    ext_days_used: int                          # working days after 31/10 already given
    ext_days_max: int                           # self_ext_max_days of the policy (POL-2026: 5)
    self_weight: float | None                   # 30 (PM-10: the employee sees the weights in the tab Year-End, BR-33.1)
    l1_weight: float | None                     # 70
    self_missing: bool                          # flag Thiếu self-rating (BR-34.2)


class YearEnd(MidYear):
    phase: str                                  # YE
    ye: YearEndInfo


class ExtendIn(Strict):
    revision: int | None = None
    due_date: str | None = None                 # yyyy-mm-dd
    reason: str | None = None
