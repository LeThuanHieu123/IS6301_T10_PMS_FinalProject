"""Request / response shapes of menu 2.1 KRA - KPI Library (INC-3). Every form field is optional on purpose: a
missing value comes back as a message under its input (`fields`), not as a 422."""
from decimal import Decimal

from pydantic import BaseModel

from app.api.stamp_models import Stamps


class KraIn(BaseModel):
    kra_name: str | None = None
    description: str | None = None      # rich text, CR-015 mục 4


class KraRow(Stamps):
    kra_code: str
    kra_name: str
    description: str | None
    status: str
    kpi_count: int
    addable: bool
    allowed_actions: list[str]
    blocked: dict[str, str]


class KraList(BaseModel):
    rows: list[KraRow]
    can_create: bool


class KpiIn(BaseModel):
    kra_code: str | None = None
    kpi_name: str | None = None
    description: str | None = None
    unit: str | None = None
    progress_type: str | None = None
    direction: str | None = None
    cumulative: str | None = None
    target: Decimal | None = None
    achievement_input: str | None = None
    data_source: str | None = None


class KpiRow(Stamps):
    kpi_code: str
    kra_code: str
    kra_name: str
    kpi_name: str
    description: str
    unit: str | None
    progress_type: str
    direction: str
    cumulative: str
    target: float                          # required (Data_Dictionary, CR-014)
    achievement_input: str
    data_source: str | None
    status: str
    template_count: int
    addable: bool
    allowed_actions: list[str]
    blocked: dict[str, str]


class KpiList(BaseModel):
    rows: list[KpiRow]
    can_create: bool


class KpiTemplateRef(BaseModel):
    template_code: str
    template_name: str
    status: str
    version: int | None


class KpiDetail(KpiRow):
    locked_fields: dict[str, str]
    templates: list[KpiTemplateRef]


class CheckOut(BaseModel):
    ok: bool
