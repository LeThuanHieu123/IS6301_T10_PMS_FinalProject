"""Request / response shapes of the Mid-Year block, menu 5 and menu 6 (INC-6, brief INC-06). Inputs forbid unknown fields."""
from pydantic import BaseModel, ConfigDict

from app.api.option_models import Option
from app.api.stamp_models import Stamps
from app.api.template_models import Level


class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid')


class LineIn(Strict):
    kpi_code: str
    achievement: float | str | None = None
    level: str | None = None
    note: str | None = None


class RatingIn(Strict):
    revision: int | None = None
    lines: list[LineIn] = []


class SuggestIn(Strict):
    side: str                                   # Employee / L1
    kpi_code: str
    achievement: float | str | None = None


class CommentIn(Strict):
    kpi_code: str | None = None                 # empty = comment chung
    content: str


class FileIn(Strict):
    kpi_code: str
    side: str                                   # Employee / L1
    file_name: str
    content_base64: str


class Milestone(BaseModel):
    reached: bool                               # Đạt / Chưa đạt mốc giữa năm (BR-17.6)
    year_pct: float                             # số so với cả năm
    base: float                                 # mốc giữa năm = 50% target


class Suggestion(BaseModel):
    progress: float | None
    suggested: str | None
    milestone: Milestone | None
    fill: float | None


class FileOut(BaseModel):
    id: int
    name: str
    type: str
    size: int
    by: str
    at: str | None
    can_remove: bool


class SideOut(Suggestion):
    achievement: float | None
    level: str | None
    note: str | None
    edited: bool
    files: list[FileOut]


class Bar(BaseModel):
    source: str                                 # l1 / self (BR-17.4)
    progress: float | None
    fill: float | None
    milestone: Milestone | None


class CommentOut(BaseModel):
    id: int
    kpi_code: str | None
    author: str
    emp_code: str
    role: str
    acting_for: str | None
    at: str | None
    content: str
    mine: bool


class MyKpi(BaseModel):
    kpi_code: str
    kpi_name: str
    weight_in_kra: float
    effective_weight: float
    target: float
    unit: str | None
    progress_type: str
    direction: str
    cumulative: str
    auto_rating: str
    levels: list[str]
    rubric: list[Level]
    self: SideOut | None
    l1: SideOut | None
    bar: Bar | None
    comments: list[CommentOut]


class MyKra(BaseModel):
    kra_code: str
    kra_name: str
    kra_weight: float
    kpis: list[MyKpi]


class ActingFor(BaseModel):
    emp_code: str
    full_name: str


class Rater(BaseModel):
    emp_code: str
    full_name: str
    acting_for: ActingFor | None


class MyDates(BaseModel):
    start: str
    self_due: str
    l1_due: str
    close: str
    comments_until: str


class SideState(BaseModel):
    visible: bool
    submitted_at: str | None
    submitted_by: str | None = None


class MyCounts(BaseModel):
    kpis: int
    self: int | None
    l1: int | None
    comments: int


class MidYear(BaseModel):
    goal_sheet_id: str
    emp_code: str
    full_name: str
    designation: str
    org_code: str
    cycle_code: str
    cycle_name: str
    cycle_status: str
    status: str
    my_incomplete: bool
    l1: str | None
    rater: Rater | None
    viewer: str                                 # EMP / L1 / CAHR / CHR (core/visibility.py)
    dates: MyDates
    banner: str | None
    self_side: SideState
    l1_side: SideState
    kras: list[MyKra]
    comments: list[CommentOut]
    counts: MyCounts
    revision: int
    allowed_actions: list[str]
    blocked: dict[str, str]


class TeamRow(Stamps):
    goal_sheet_id: str
    cycle_code: str
    emp_code: str
    full_name: str
    designation: str
    category: str
    org_code: str
    acting_for: str | None                      # "Làm thay cho …" (BR-45.2)
    status: str
    my_incomplete: bool
    self_submitted_at: str | None
    l1_submitted_at: str | None
    comments: int
    card: str                                   # waiting_self / waiting_me / done / incomplete / other


class TeamList(BaseModel):
    cycles: list[Option]
    cycle: str | None
    rows: list[TeamRow]


class MyAppraisal(BaseModel):
    cycles: list[Option]
    cycle: str | None
    goal_sheet_id: str | None
