"""Menu 1: Overview and reports under PM-37, including the read-only Excel export."""
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

from app.api.dashboard_models import DashboardOverview, DashboardReport, ReportId
from app.core import clock
from app.core.permissions import Granted, require
from app.data.db import get_db
from app.services.dashboard import excel, reports
from app.services.dashboard.overview import overview
from app.services.dashboard.scope import Filters, default_year

router = APIRouter(prefix='/api/dashboard')
DashboardAccess = Annotated[list[Granted], Depends(require('PM-37', 'R'))]
DB = Annotated[Session, Depends(get_db)]
Year = Annotated[int | None, Query(ge=1900, le=9999)]
ReportFilters = Annotated[Filters, Depends()]


@router.get('/overview', response_model=DashboardOverview)
def get_overview(found: DashboardAccess, db: DB, year: Year = None):
    day = clock.today(db)
    return overview(db, found[0].actor, {g.role for g in found}, year or default_year(db, day), day)


@router.get('/reports/{report_id}', response_model=DashboardReport)
def get_report(report_id: ReportId, found: DashboardAccess, db: DB, filters: ReportFilters,
               year: Year = None, compare_year: Year = None):
    day = clock.today(db)
    return reports.get_report(db, found[0].actor, {g.role for g in found}, report_id, year or default_year(db, day),
                              compare_year, filters, day)


@router.get('/reports/{report_id}/export', response_class=Response, responses={200: {'content': {excel.MIME: {}}}})
def export_report(report_id: ReportId, found: DashboardAccess, db: DB, filters: ReportFilters,
                  year: Year = None, compare_year: Year = None):
    report = get_report(report_id, found, db, filters, year, compare_year)
    filename = f"{report_id}-{report['year']}.xlsx"
    return Response(excel.workbook(report['tables']), media_type=excel.MIME,
                    headers={'Content-Disposition': f'attachment; filename="{filename}"'})
