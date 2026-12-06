"""Shapes of the menu 4 API (brief INC-08 "INC-8" mục API). Scores and shares are Decimal strings (6 digits; a level
percent 4 digits, -0.1500) so the screen shows exactly what the backend computed."""
from pydantic import BaseModel

from app.api.midyear_models import Strict


class NormCycle(BaseModel):
    code: str                           # CYC-2026
    name: str                           # Appraisal Year 2026 (cycle_options, like menu 3)
    year: int


class PoolRow(BaseModel):
    cycle_id: int
    cycle_code: str
    org_code: str
    org_name: str
    cycle_status: str
    people: int
    waiting: int
    missing: int
    suggested_pct: str | None
    pool_pct: str | None
    published: bool


class PoolLevel(BaseModel):
    level_code: str
    pct: str
    reason: str
    round_no: int
    status: str


class LevelRow(BaseModel):
    level_code: str
    points: int
    standard_share: str
    tolerance: str
    expected: str                       # standard share × people, exact
    expected_people: int                # the same rounded half-up to a whole person: the one shown (CR-033 B4)
    count: int
    share: str
    deviation: str                      # share − standard (docx Bảng 41 "% lệch", review G4.8 lượt 0 F5)
    warn: bool
    post_count: int
    post_share: str
    post_deviation: str                 # Final (Post Norm) − standard: the corner "Lệch" of a level card (CR-034 B1)
    post_warn: bool
    alert: bool                         # what the screen warns about: post_warn while the campus is not published (CR-034 B1, B3)


class Member(BaseModel):
    goal_sheet_id: str
    emp_code: str
    full_name: str
    designation: str
    category: str | None
    status: str
    self_missing: bool
    late_entry: bool                    # vào sau khi áp mức campus: Pre-Normalized while the pool has a level (DR-25)
    pre_norm_score: str | None
    pre_norm_level: str | None
    own_pct: str | None
    pct: str | None                     # null while Pre-Normalized (review G4.8 lượt 0 F10)
    post_score: str | None
    post_level: str | None
    changed: bool


class Person(BaseModel):
    goal_sheet_id: str
    emp_code: str
    full_name: str
    status: str


class PublishBlock(BaseModel):
    code: str                           # BR-44.5
    message: str


class LevelRef(BaseModel):
    level_code: str
    name: str
    pct: str


class PublishInfo(BaseModel):
    """Numbers of the confirm box of Publish (CR-033, decision 0035 B5, C1): counts only, never who."""
    people: int
    normalized: int                     # people with a level (Normalized)
    pending: int                        # people still without one (Pre-Normalized): No Change 0% when publishing
    pool_level: LevelRef | None         # level of the campus (it never covers a late entry by itself, DR-25)
    waiting: int                        # people waiting for the L1 (BR-44.5)
    l1_last_date: str                   # latest date of the L1 (policy of the cycle)
    no_change: LevelRef
    block: PublishBlock | None


class Board(BaseModel):
    cycle_id: int
    revision: int                       # Σ round_no of the records: sent back by level / publish (DR-05)
    cycle_code: str
    org_code: str
    org_name: str
    year: int
    cycle_status: str
    people: int
    ideal_mean: str
    pool_mean: str | None
    gap: str | None
    suggested_pct: str | None
    suggested_code: str | None
    min_pool_size: int
    pool_level: PoolLevel | None
    recommended: int
    normalized_for: int
    distribution: list[LevelRow]
    members: list[Member]
    waiting: list[Person]
    missing: list[Person]
    allowed_actions: list[str]          # open_publish = the confirm box opens; publish = it can publish now
    publish_info: PublishInfo


class Preview(BaseModel):
    distribution: list[LevelRow]
    members: list[Member]
    changed_count: int
    people: int
    off_before: list[str]               # levels off the guideline on Final now (CR-034 B12: "Mức lệch guideline: 5 → 3")
    off_after: list[str]                # the same with the level being tried


class PreviewIn(Strict):
    level_code: str | None = None
    people: dict[str, str] | None = None


class NormLevelIn(Strict):
    level_code: str | None = None
    reason: str | None = None
    revision: int | None = None         # board revision the screen read (DR-05)


class PublishIn(Strict):
    revision: int | None = None
    reason: str | None = None           # reason of No Change for people still without a level (BR-24.2, CR-033)


class RecordRow(BaseModel):
    round_no: int | None
    level_code: str | None
    scope_type: str
    target: str
    target_name: str
    event: str
    note: str | None
    by: str
    at: str
    status: str | None


class GuidelineRow(BaseModel):
    level_code: str
    points: int
    standard_share: str
    tolerance: str


class LevelItem(BaseModel):
    level_code: str
    name: str
    pct: str


class SettingsOut(BaseModel):
    guideline: list[GuidelineRow]
    ideal_mean: str
    min_pool_size: int
    levels: list[LevelItem]
    updated_by: str | None
    updated_at: str | None
    snapshot_at: str | None             # a published cycle: when its snapshot was kept (BR-27.3), the tab is read only
    allowed_actions: list[str]          # save_settings (PM-36 U; not for a published cycle, BR-27.3)


class GuidelineIn(Strict):
    level_code: str
    standard_share: float
    tolerance: float


class SettingsIn(Strict):
    guideline: list[GuidelineIn]
    min_pool_size: int | None = None
    cycle_id: int | None = None         # the cycle being viewed: a published one refuses the save (BR-27.3)
