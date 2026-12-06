"""Shapes of the Year-End API (brief INC-07 "INC-7a", "INC-7b"): the block is the Mid-Year block plus `phase`, `ye`, `score`
and `talk`, so the page reuses the Mid-Year parts; the extension of menu 3; the talk L1 ↔ HR."""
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
    l1_due: str                                 # 30/11: reminder date of the L1 (BR-44.1)
    l1_last: str                                # 15/12/2026: latest date of the policy, the L1 side locks after it
    l1_missing: bool                            # flag Thiếu L1 rating (BR-44.3)


class KpiScore(BaseModel):
    kpi_code: str
    score: float
    level: str


class KraScore(BaseModel):
    kra_code: str
    kra_name: str
    kra_weight: float
    self: float
    l1: float
    score: float
    level: str


class YearEndScore(BaseModel):
    """Score before normalization (BR-20, BR-21, PM-31): Campus HR, Corporate HR and the person rating once the L1 submitted."""
    self_weight: float
    l1_weight: float
    self_total: float
    l1_total: float
    total: float
    level: str
    self_level: str
    l1_level: str
    kpis: list[KpiScore]
    kras: list[KraScore]


class TalkOut(BaseModel):
    id: int
    kpi_code: str | None
    author: str
    emp_code: str
    role: str
    acting_for: str | None
    at: str | None
    content: str
    mine: bool


class FinalResult(BaseModel):
    """Result after publish (PM-35, BR-36.5, BR-36.8, BR-44.6; INC-8): pct / score only for the L1 and HR."""
    missing: bool                               # YE Manager-Missing of a published pool: "Chưa có kết quả"
    message: str | None
    level: str | None                           # final rating
    self_total: float | None
    l1_total: float | None
    adjusted: bool                              # final rating ≠ level of the totals (BR-36.8)
    note: str | None                            # "Đã điều chỉnh khi chuẩn hóa" for the employee
    pct: float | None                           # level applied (-0.15); null for the employee
    score: float | None                         # score after normalization; null for the employee
    pre_score: float | None = None              # score before normalization (CR-031 C5); null for the employee
    pool_pct: float | None = None               # level of the pool (menu 4); null for the employee
    own_pct: float | None = None                # level of his own when menu 4 gave one; null otherwise / for the employee
    own_reason: str | None = None               # reason of that level of his own (BR-24.2)
    published_date: str | None


class YearEnd(MidYear):
    phase: str                                  # YE
    ye: YearEndInfo
    score: YearEndScore | None
    talk: list[TalkOut] | None                  # null: the viewer may not see the talk (the employee, VIS-6)
    final: FinalResult | None = None            # null before publish (INC-8)


class ExtendIn(Strict):
    revision: int | None = None
    due_date: str | None = None                 # yyyy-mm-dd
    reason: str | None = None


class TalkIn(Strict):
    kpi_code: str | None = None
    content: str | None = None
