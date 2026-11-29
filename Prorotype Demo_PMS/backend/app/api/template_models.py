"""Request / response shapes of menu 2.2 template bản gốc (INC-3). Weights in %, numbers as numbers; every write
carries the revision the screen was showing (DR-05)."""
from decimal import Decimal

from pydantic import BaseModel

from app.api.library_models import KpiIn
from app.api.option_models import Option
from app.api.stamp_models import Stamps


class KpiLineIn(BaseModel):
    kpi_code: str | None = None             # a KPI of the library …
    new_kpi: KpiIn | None = None            # … or a KPI created inside the template (BR-03.3)
    weight_in_kra: Decimal | None = None


class KraLineIn(BaseModel):
    kra_code: str
    kra_weight: Decimal | None = None
    kpis: list[KpiLineIn] = []


class TemplateIn(BaseModel):
    template_name: str | None = None
    description: str | None = None          # prototype field, CR-014
    designation_codes: list[str] = []
    applicable_campus_codes: list[str] = []   # Cơ sở áp dụng (v18, BR-38.9)
    kras: list[KraLineIn] = []
    revision: int | None = None             # save only


class LevelIn(BaseModel):
    level_code: str
    enabled: bool = True
    range_from: Decimal | None = None
    description: str | None = None


class RubricIn(BaseModel):
    revision: int | None = None
    levels: list[LevelIn]


class ResetIn(BaseModel):
    revision: int | None = None
    part: str


class RevisionIn(BaseModel):
    revision: int | None = None


class RevokeIn(RevisionIn):
    reason: str | None = None


class Level(BaseModel):
    level_code: str
    points: int
    label: str
    enabled: str
    range_from: float | None
    range_to: float | None
    description: str
    is_default_range: str
    is_default_desc: str
    merged_into: str | None
    absorbs: list[str]
    eff_from: float | None
    eff_to: float | None
    eff_from_exclusive: bool
    eff_to_inclusive: bool


class ChangeMark(BaseModel):
    """An item a campus request changes (v18, page of a request): New / Old as text, the old rubric for a rubric line."""
    key: str
    item: str
    old: str | None = None
    new: str | None = None
    note: str | None = None
    reject_reason: str | None = None
    rubric_old: list[Level] | None = None


class KpiLine(BaseModel):
    kpi_code: str
    kpi_name: str
    description: str | None = None        # KPI attribute, shown on the KPI card of the tab KRA & KPI (CR-015 mục 6); none in versions before
    kpi_status: str
    unit: str | None
    progress_type: str
    direction: str
    cumulative: str
    target: float | None
    auto_rating: str
    data_source: str | None
    weight_in_kra: float
    effective_weight: float
    rubric_status: str
    rubric: list[Level]
    rubric_actions: list[str]
    kpi_actions: list[str]
    campus_part: bool = False             # INC-4, Campus HR: KPI added / weight changed by the campus (chip "Riêng")
    rubric_campus: bool = False           # INC-4: rubric riêng of the campus
    changed: bool = False                 # INC-4: changed by a new bản gốc version (icon, BR-40.3)
    change: ChangeMark | None = None      # v18, page of a request: weight / added KPI (New / Old)
    rubric_change: ChangeMark | None = None


class KraLine(BaseModel):
    kra_code: str
    kra_name: str
    kra_weight: float
    sort_order: int | None
    kpi_total: float
    kpis: list[KpiLine]
    campus_part: bool = False
    changed: bool = False
    change: ChangeMark | None = None      # v18, page of a request
    removed_kpis: list[ChangeMark] = []


class TemplateRow(Stamps):
    template_code: str
    template_name: str
    version: int | None                   # None until the first publish (decision 0019 B3)
    revision: int                         # DR-05: delete from the list carries it
    status: str
    template_status: str
    designation_codes: list[str]
    designations: list[str]
    categories: list[str] = []            # Academic / Non-Academic of its designations (tabs, decision 0022 B3)
    base_version: int | None = None       # Campus HR: Global Version áp dụng of his campus in the cycle (own column)
    applicable_campus_codes: list[str]    # Cơ sở áp dụng: the tables for Corporate HR, the published version for Campus HR
    kra_count: int
    kpi_count: int
    published_date: str | None
    delete_note: str | None = None        # when delete is allowed: goal sheets that go to Exception (decision 0021 B1)
    published_by: str | None
    allowed_actions: list[str]


class WaitingTemplate(BaseModel):
    template_code: str
    count: int                            # employees of the campus not given yet because this template is not Applied


class TemplateList(BaseModel):
    rows: list[TemplateRow]
    can_create: bool
    cycles: list[Option] = []             # cycle selector of Campus HR (decision 0022 B3); Corporate HR: none (0024 B2)
    cycle: str | None = None              # chosen cycle: the campus status is the one of this cycle
    waiting: list[WaitingTemplate] = []   # Campus HR: notice "TPL-NAS chưa Apply: 2 nhân viên chưa được giao" (decision 0023 B2)


class DesignationRef(BaseModel):
    code: str
    name: str


class CampusRow(Stamps):
    org_code: str
    org_name: str
    cycle_code: str                       # v19: one row per template + campus + cycle
    status: str
    base_version: int                     # Global Version áp dụng: version of the bản gốc the campus received / builds on
    current: str | None                   # bản đang dùng: "v1", "v1 + phần riêng (1)"; none before the first Apply ("—")
    carried: str | None = None            # New row of a new cycle: the version carried from the cycle before (BR-40.7)
    pending_request: str | None


class CampusPart(BaseModel):
    key: str
    item: str
    value: str | None                     # None: the campus drops the item


class CampusChange(BaseModel):
    key: str
    item: str
    current: str | None                   # None: not in that side (shown "—")
    new: str | None
    choices: list[str]                    # Theo, Giữ; attributes only Theo (BR-40.3)


class CampusInfoChange(BaseModel):
    item: str
    old: str | None = None
    new: str | None = None


class CampusBlock(CampusRow):
    """The bản campus of the Campus HR's own campus (INC-4)."""
    latest_version: int
    revision: int                         # DR-05 of the bản campus
    working: bool                         # the cycle the campus works on (else only looked at)
    approved_request: str | None          # Approved: the request whose version waits for Apply (decision 0022 B2)
    has_current: bool
    part: list[CampusPart]
    changes: list[CampusChange]
    info_changes: list[CampusInfoChange]
    pending_requested_at: str | None
    lock_date: str | None
    allowed_actions: list[str]
    blocked: dict[str, str]


class RubricChung(BaseModel):
    """Rubric chung of the template (CR-011), in % of target."""
    rubric_status: str
    rubric: list[Level]
    rubric_actions: list[str]


class TemplateDetail(TemplateRow):
    cycles: list[Option] = []
    cycle: str | None = None
    shown_version: int | None
    description: str | None               # prototype field, CR-014 mục 3
    designation_list: list[DesignationRef]
    revoked_by: str | None
    revoked_at: str | None
    revoke_reason: str | None
    has_submitted_goal: bool
    kras: list[KraLine]
    rubric_chung: RubricChung | None
    kra_total: float
    effective_total: float
    weight_problems: list[str]
    publish_problems: list[str]
    blocked: dict[str, str]
    campuses: list[CampusRow]
    campus: CampusBlock | None = None     # Campus HR only (INC-4)


class Change(BaseModel):
    item: str
    old: str | None = None
    new: str | None = None


class TemplateHistoryRow(BaseModel):
    kind: str
    version: int | None
    by: str
    biz_date: str
    at: str
    reason: str | None
    event: str | None
    changes: list[Change]
