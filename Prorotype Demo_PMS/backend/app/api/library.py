"""Menu 2.1 KRA - KPI Library (PM-04): Corporate HR creates and edits KRA / KPI; Campus HR reads (Active KPIs only).
Rules live in services/library."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.library_models import CheckOut, KpiDetail, KpiIn, KpiList, KraIn, KraList, KraRow
from app.core.permissions import Granted, require
from app.data.db import get_db
from app.services.library import kpis, kras

router = APIRouter(prefix='/api')


@router.get('/kras', response_model=KraList)
def list_kras(found: list[Granted] = Depends(require('PM-04', 'R')), db: Session = Depends(get_db)):
    return kras.list_kras(db, found[0].actor)


@router.post('/kras', response_model=KraRow)
def create_kra(data: KraIn, found: list[Granted] = Depends(require('PM-04', 'C')), db: Session = Depends(get_db)):
    return kras.create(db, found[0].actor, data.model_dump())


@router.put('/kras/{code}', response_model=KraRow)
def rename_kra(code: str, data: KraIn, found: list[Granted] = Depends(require('PM-04', 'U')), db: Session = Depends(get_db)):
    return kras.rename(db, found[0].actor, code, data.model_dump())


@router.post('/kras/{code}/activate', response_model=KraRow)
def activate_kra(code: str, found: list[Granted] = Depends(require('PM-04', 'U')), db: Session = Depends(get_db)):
    return kras.activate(db, found[0].actor, code)


@router.post('/kras/{code}/inactivate', response_model=KraRow)
def inactivate_kra(code: str, found: list[Granted] = Depends(require('PM-04', 'U')), db: Session = Depends(get_db)):
    return kras.inactivate(db, found[0].actor, code)


@router.get('/kpis', response_model=KpiList)
def list_kpis(found: list[Granted] = Depends(require('PM-04', 'R')), db: Session = Depends(get_db)):
    return kpis.list_kpis(db, found[0].actor, found)


@router.post('/kpis/check', response_model=CheckOut)
def check_kpi(data: KpiIn, found: list[Granted] = Depends(require('PM-04', 'C')), db: Session = Depends(get_db)):
    return kpis.check(db, data.model_dump())


@router.get('/kpis/{code}', response_model=KpiDetail)
def get_kpi(code: str, found: list[Granted] = Depends(require('PM-04', 'R')), db: Session = Depends(get_db)):
    return kpis.detail(db, found[0].actor, found, code)


@router.post('/kpis', response_model=KpiDetail)
def create_kpi(data: KpiIn, found: list[Granted] = Depends(require('PM-04', 'C')), db: Session = Depends(get_db)):
    return kpis.create(db, found[0].actor, found, data.model_dump())


@router.put('/kpis/{code}', response_model=KpiDetail)
def save_kpi(code: str, data: KpiIn, found: list[Granted] = Depends(require('PM-04', 'U')), db: Session = Depends(get_db)):
    return kpis.update(db, found[0].actor, found, code, data.model_dump())


@router.post('/kpis/{code}/activate', response_model=KpiDetail)
def activate_kpi(code: str, found: list[Granted] = Depends(require('PM-04', 'U')), db: Session = Depends(get_db)):
    return kpis.activate(db, found[0].actor, found, code)


@router.post('/kpis/{code}/inactivate', response_model=KpiDetail)
def inactivate_kpi(code: str, found: list[Granted] = Depends(require('PM-04', 'U')), db: Session = Depends(get_db)):
    return kpis.inactivate(db, found[0].actor, found, code)
