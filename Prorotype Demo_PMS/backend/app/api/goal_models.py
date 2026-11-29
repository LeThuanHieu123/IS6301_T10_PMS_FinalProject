"""Request / response shapes of menu 3 Employee Goal Setting (INC-5, brief INC-05). Inputs forbid unknown fields."""
from pydantic import BaseModel, ConfigDict

from app.api.option_models import Option
from app.api.stamp_models import Stamps
from app.api.template_models import Level


class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid')


class ViewedIn(Strict):
    kpi_code: str


class SubmitIn(Strict):
    revision: int | None = None


class ReassignIn(Strict):
    template_code: str
    revision: int | None = None
    check: bool = False


class SheetRevision(Strict):
    goal_sheet_id: str
    revision: int | None = None


class ReassignManyIn(Strict):
    """Giao lại template for several rows "trùng template" at once (menu 3, decision 0022 B3)."""
    sheets: list[SheetRevision]
    template_code: str
    check: bool = False


class GoalRow(Stamps):
    goal_sheet_id: str | None                   # None: an employee not given goals yet (template not Applied, decision 0022 B1)
    cycle_code: str
    emp_code: str
    full_name: str
    designation: str
    org_code: str
    template_code: str | None
    source_version: str | None
    l1: str | None
    assign_result: str                          # Đã giao / Chưa giao / Chưa có template / Trùng template
    exception_note: str | None
    category: str                               # Academic / Non-Academic (Employee Category of the designation)
    card: str                                   # pending (chưa giao / trùng / chưa có template) / not_given / assigned / submitted
    candidates: list[str]                       # templates of a row "trùng template" (Giao lại template)
    submitted_at: str | None
    due: str | None                             # hạn nộp mục tiêu, or hạn Submit lại after a re-apply
    reapplied: bool
    overdue: bool
    relation: str                               # Của tôi / Direct report / Campus mình / Mọi campus (DR-36)
    status: str | None
    revision: int | None                        # DR-05 of "Giao lại template" on several rows; None while not given
    allowed_actions: list[str]


class GoalList(BaseModel):
    cycles: list[Option]
    cycle: str | None
    rows: list[GoalRow]
    relations: list[str]
    campuses: list[Option] = []                 # campus selector of Corporate HR (more than one campus), else empty


class Person(BaseModel):
    emp_code: str
    name: str
    note: str


class TemplateCount(BaseModel):
    template_code: str
    count: int


class AssignPreview(BaseModel):
    """What an Apply at menu 2.2 does to the goal sheets of the campus (confirm box, BR-39.5, decision 0022 B1)."""
    cycle: str
    org_code: str
    assign: list[TemplateCount]
    assign_total: int
    resolved: int                               # Exception that now get goals
    multiple: list[Person]
    no_template: list[Person]
    not_applied: int                            # people whose template the campus has not Applied yet (not given)
    goal_due: str | None
    blocked: str | None                         # why goals cannot be given in the cycle now


class OldLine(BaseModel):
    kra_code: str
    weight_in_kra: float
    target: float
    unit: str | None
    progress_type: str
    direction: str
    cumulative: str
    auto_rating: str
    rubric: list[Level]


class LineChange(BaseModel):
    kinds: list[str]
    old: OldLine | None


class GoalKpi(BaseModel):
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
    rubric: list[Level]
    viewed: bool | None                         # only for the employee himself (BR-15.1)
    change: LineChange | None


class GoalKra(BaseModel):
    kra_code: str
    kra_name: str
    kra_weight: float
    old_kra_weight: float | None
    changed: bool
    kpis: list[GoalKpi]


class RemovedKpi(BaseModel):
    kpi_code: str
    kpi_name: str
    kra_code: str
    weight_in_kra: float


class RemovedKra(BaseModel):
    kra_code: str
    kra_name: str
    kra_weight: float


class Choice(BaseModel):
    template_code: str
    source_version: str | None
    kra_count: int
    kpi_count: int
    blocked: str | None


class GoalDetail(GoalRow):
    goal_sheet_id: str                          # a detail is always a goal sheet
    status: str
    cycle_name: str
    cycle_status: str
    owner: bool
    reports_to: str | None
    goal_due: str | None
    reapplied_at: str | None
    resubmit_due: str | None
    submitted_by: str | None
    kras: list[GoalKra]
    removed_kpis: list[RemovedKpi]
    removed_kras: list[RemovedKra]
    kra_count: int
    kpi_count: int
    viewed_count: int | None
    changed_count: int
    choices: list[Choice]
    revision: int
    blocked: dict[str, str]


class ReassignOut(Choice):
    goal_sheet_id: str


class GoalHistoryRow(BaseModel):
    at: str
    event: str
    by: str
    from_status: str | None
    to_status: str | None
    reason: str | None


class ViewedOut(BaseModel):
    counted: bool
    viewed_count: int
    can_submit: bool
    blocked: str | None
