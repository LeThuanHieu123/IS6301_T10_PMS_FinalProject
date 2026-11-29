"""Request / response shapes of the bản campus (menu 2.2, INC-4). Inputs forbid unknown fields: a campus never sends
target, cách đo, chiều tốt or Auto Rating (BR-10.2), and Corporate HR never edits a request (BR-11.2)."""
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.api.goal_models import AssignPreview
from app.api.stamp_models import Stamps
from app.api.template_models import ChangeMark, DesignationRef, KraLine, Level, LevelIn, RubricChung


class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid')


class CampusKpiIn(Strict):
    kpi_code: str
    weight_in_kra: Decimal | None = None


class CampusKraIn(Strict):
    kra_code: str
    kra_weight: Decimal | None = None
    kpis: list[CampusKpiIn] = []


class ProposalIn(Strict):
    kras: list[CampusKraIn]
    rubrics: dict[str, list[LevelIn]] = {}     # proposed campus rubrics; a KPI not here keeps the bản gốc rubric
    note: str | None = None
    revision: int | None = None
    check: bool = False                         # True: run everything, save nothing (confirm box)


class VersionIn(Strict):
    keep: list[str] = []                        # items kept at the value in force (Giữ); the rest follow (Theo)
    note: str | None = None
    revision: int | None = None
    check: bool = False


class ApplyIn(Strict):
    mode: str                                   # follow | approved | original (decision 0022 B2)
    revision: int | None = None
    check: bool = False                         # True: say the status after, save nothing (confirm box)


class ApproveIn(Strict):
    comment: str | None = None


class RejectIn(Strict):
    reason: str | None = None
    line_reasons: dict[str, str] = {}           # item key → reason of that line (BR-11.1)


class WithdrawIn(Strict):
    reason: str | None = None


class Line(BaseModel):
    key: str
    item: str
    old: str | None = None
    new: str | None = None
    note: str | None = None
    reject_reason: str | None = None


class Resubmit(BaseModel):
    """BR-39.5 (INC-5): goal sheets that must be submitted again when the bản đang dùng changes, and the due date."""
    count: int
    due: str | None                             # None when it depends on the approval day (Gửi duyệt)
    text: str | None                            # the sentence of the confirm box; None when nobody is affected


class Outcome(BaseModel):
    needs_approval: bool
    status_after: str
    lines: list[Line]
    req_code: str | None
    resubmit: Resubmit | None = None
    assign: AssignPreview | None = None         # confirm box: goal sheets the Apply gives (decision 0022 B1)


class ApplyOut(BaseModel):
    status_after: str
    part: int                                   # number of campus items in the bản đang dùng after Apply
    resubmit: Resubmit | None = None
    assign: AssignPreview | None = None         # confirm box: goal sheets the Apply gives (decision 0022 B1)


class ResetLevel(BaseModel):
    """One level after a Reset To Default, in the shape of the rubric form (numbers as numbers)."""
    level_code: str
    enabled: bool
    range_from: float | None
    description: str


class ResetIn(Strict):
    kpi_code: str
    part: str                                   # range | description | both (BR-07.2)
    levels: list[LevelIn] = []


class RequestRow(Stamps):
    req_code: str
    template_code: str
    template_name: str
    org_code: str
    org_name: str
    cycle_code: str
    base_version: int
    change_count: int
    status: str
    requested_by: str
    requested_at: str
    reviewed_by: str | None
    reviewed_at: str | None
    review_comment: str | None
    allowed_actions: list[str]


class RequestLine(Line):
    rubric_new: list[Level] | None = None
    rubric_old: list[Level] | None = None
    progress_type: str | None = None
    unit: str | None = None


class RequestGroup(BaseModel):
    """Tab Yêu cầu sửa đổi (v18, DR-50): a template and its requests (every status), newest first."""
    template_code: str
    template_name: str
    template_status: str
    version: int
    waiting: int                                # requests Waiting Approval in this group
    request_count: int
    template_open: bool                         # False: Campus HR no longer sees the template (BR-38.10), name without link
    requests: list[RequestRow]


class RequestGroups(BaseModel):
    waiting_templates: int                      # the number on the tab: templates with a request waiting (not requests)
    groups: list[RequestGroup]


class RequestTemplate(BaseModel):
    """The whole template the campus proposes, the items of the request marked New / Old (v18, decision 0018 B4)."""
    template_name: str
    description: str | None
    designation_list: list[DesignationRef]
    applicable_campus_codes: list[str]
    kras: list[KraLine]
    removed_kras: list[ChangeMark]
    rubric_chung: RubricChung | None
    kra_total: float
    effective_total: float
    weight_problems: list[str]
    publish_problems: list[str]


class RequestDetail(RequestRow):
    note: str | None
    status_before: str
    lines: list[RequestLine]
    template_open: bool                         # link to the template page (BR-38.9, BR-38.10)
    template: RequestTemplate
    blocked: dict[str, str]
    resubmit: Resubmit | None = None            # v19: always None, approving changes no goal sheet (decision 0022 B2)
