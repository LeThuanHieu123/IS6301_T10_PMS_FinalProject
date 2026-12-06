"""Dashboard transport types. Decimal values serialize as strings."""
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel

ReportId = Literal['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8', 'D9', 'D10']
Cell = str | int | Decimal | bool | date | None


class ReportLink(BaseModel):
    id: ReportId
    title: str


class DashboardTable(BaseModel):
    title: str
    columns: list[str]
    rows: list[list[Cell]]


class DashboardMetric(BaseModel):
    label: str
    value: Cell
    report: ReportId | None
    note: str | None


class DashboardTask(BaseModel):
    label: str
    count: int
    path: str


class DashboardTab(BaseModel):
    role: str
    label: str
    metrics: list[DashboardMetric]
    tasks: list[DashboardTask]
    tables: list[DashboardTable]
    reports: list[ReportLink]


class DashboardOverview(BaseModel):
    year: int
    years: list[int]
    tabs: list[DashboardTab]
    reports: list[ReportLink]


class FilterOption(BaseModel):
    value: str
    label: str


class ReportFilter(BaseModel):
    key: Literal['org', 'department', 'l1', 'category', 'employee']
    label: str
    options: list[FilterOption]


class DashboardReport(ReportLink):
    year: int
    filters: list[ReportFilter]
    tables: list[DashboardTable]
