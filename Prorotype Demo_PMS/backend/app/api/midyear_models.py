"""Request / response shapes of the Mid-Year block, menu 5 and menu 6 (INC-6, brief INC-06). Inputs forbid unknown fields."""
from typing import Literal

from pydantic import BaseModel, ConfigDict

from app.api.option_models import Option
from app.api.result_models import LevelResult
from app.api.stamp_models import Stamps
from app.api.step_models import NoticeLine, ReviewStep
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


class ReactionIn(Strict):
    reaction: str | None = None                 # like / love / clap / wow / sad; empty = take back (BR-16.6)


class SummaryIn(Strict):
    revision: int | None = None
    achievements: str | None = None             # the five boxes of the Tổng kết tab (BR-47.1); empty = nothing
    strengths: str | None = None
    challenges: str | None = None
    improvements: str | None = None
    action_plan: str | None = None


class FileIn(Strict):
    kpi_code: str | None = None                 # empty = file of the Tổng kết tab (BR-47.2)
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


class ReactionCounts(BaseModel):
    like: int
    love: int
    clap: int
    wow: int
    sad: int


class ReactionPerson(BaseModel):
    name: str
    reaction: str


class Reactions(BaseModel):
    counts: ReactionCounts
    mine: str | None                            # the reaction of the viewer
    people: list[ReactionPerson]                # who gave what, oldest first


class CommentFileOut(BaseModel):
    id: int                                     # download: GET /api/comment-attachments/<id> (BR-16.7)
    file_name: str
    mime_type: str
    size_bytes: int
    is_image: bool                              # JPG / PNG: the page shows a small picture in the comment


class ReplyOut(BaseModel):
    id: int
    kpi_code: str | None
    author: str
    emp_code: str
    role: str
    acting_for: str | None
    at: str | None
    content: str
    mine: bool
    depth: int                                  # 0 comment, 1 .. 3 tiers of replies (BR-16.5)
    reply_to_name: str | None                   # "trả lời <tên>": only for a reply to a tier-3 reply, which stays on tier 3
    attachments: list[CommentFileOut]
    reactions: Reactions


class CommentOut(ReplyOut):
    replies: list['CommentOut']                 # the tier below, oldest first (BR-16.5): up to three tiers under a comment


class SummarySide(BaseModel):
    achievements: str
    strengths: str
    challenges: str
    improvements: str
    action_plan: str
    files: list[FileOut]
    saved_by: str | None
    on_behalf_of: str | None
    saved_at: str | None


class Summary(BaseModel):
    self: SummarySide | None                    # None = not visible yet (BR-47.3)
    l1: SummarySide | None


class MyKpi(BaseModel):
    kpi_code: str
    kpi_name: str
    weight_in_kra: float
    effective_weight: float
    description: str                            # of the KPI in the library (the goal line keeps no copy), shown in the drawer
    target: float
    unit: str | None
    progress_type: str
    direction: str
    cumulative: str
    auto_rating: str
    levels: list[str]
    rubric: list[Level]
    rubric_status: str                          # Default / Customized, as menu 2.2 says (the drawer shows it beside Xem)
    self: SideOut | None
    l1: SideOut | None
    bar: Bar | None
    comments: list[CommentOut]
    comment_count: int                          # comments and replies of this KPI


class MyKra(BaseModel):
    kra_code: str
    kra_name: str
    kra_weight: float
    kra_description: str | None                 # from the library like the KPI one, with its format (decision 0028 C4)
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
    comments: int                               # comments and replies
    general: int                                # of them, the comments chung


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
    banner_kind: str | None                     # exception / not_open / goal_first / deadlines / closed (services/midyear/window.py)
    steps: list[ReviewStep]                     # the frame of the steps (CR-031)
    notice_lines: list[NoticeLine]              # lines of the deadline bar after the dates (CR-031)
    notice_tone: Literal['info', 'warning']
    self_side: SideState
    l1_side: SideState
    kras: list[MyKra]
    comments: list[CommentOut]
    summary: Summary
    result: LevelResult                         # Kết quả Mid-Year, reference only (CR-029, BR-47.4; BR-33.2)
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
    card: str                                   # waiting_self / waiting_me / done / incomplete / missing / other


class TeamList(BaseModel):
    cycles: list[Option]
    cycle: str | None
    round: str = 'MY'                           # MY / YE: which steps the cards follow (Year-End once the cycle reached it, INC-7b)
    rows: list[TeamRow]


class MyAppraisal(BaseModel):
    cycles: list[Option]
    cycle: str | None
    goal_sheet_id: str | None
