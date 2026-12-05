"""Shapes of the menu 4 API (brief INC-08 "INC-8" mục API). Scores and shares are Decimal strings (6 digits; a level
percent 4 digits, -0.1500) so the screen shows exactly what the backend computed."""
from pydantic import BaseModel

from app.api.midyear_models import Strict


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
    expected: str
    count: int
    share: str
    deviation: str                      # share − standard (docx Bảng 41 "% lệch", review G4.8 lượt 0 F5)
    warn: bool
    post_count: int
    post_share: str
    post_deviation: str
    post_warn: bool


class Member(BaseModel):
    goal_sheet_id: str
    emp_code: str
    full_name: str
    designation: str
    category: str | None
    status: str
    self_missing: bool
    late_entry: bool                    # Mới vào pool: Pre-Normalized while the pool has a level (DR-25)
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
    code: str
    message: str
    emp_codes: list[str]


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
    allowed_actions: list[str]
    publish_block: PublishBlock | None


class Preview(BaseModel):
    distribution: list[LevelRow]
    members: list[Member]
    changed_count: int


class PreviewIn(Strict):
    level_code: str | None = None
    people: dict[str, str] | None = None


class NormLevelIn(Strict):
    level_code: str | None = None
    reason: str | None = None
    revision: int | None = None         # board revision the screen read (DR-05)


class PublishIn(Strict):
    revision: int | None = None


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


class GuidelineIn(Strict):
    level_code: str
    standard_share: float
    tolerance: float


class SettingsIn(Strict):
    guideline: list[GuidelineIn]
    min_pool_size: int | None = None
