"""Demo tools: Achievement giả lập (only in demo mode; brief INC-06 screen 5). The outside systems' numbers for KPIs with
Auto Rating On, and the "Đồng bộ" button that copies them into the goal lines (BR-18.1, PM-29: System executes)."""
from fastapi import Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.api.demo_guard import demo_router
from app.core.auth import current_actor
from app.core.context import Actor
from app.core.errors import RuleError
from app.data.db import get_db
from app.services.midyear import feed_view, sync

router = demo_router()


class FeedRow(BaseModel):
    id: int
    goal_sheet_id: str
    emp_code: str | None
    full_name: str | None
    kpi_code: str
    phase: str
    value: float
    source: str
    recorded_at: str | None
    synced_at: str | None


class FeedKpi(BaseModel):
    kpi_code: str
    kpi_name: str
    unit: str | None


class FeedTarget(BaseModel):
    goal_sheet_id: str
    emp_code: str
    full_name: str
    kpis: list[FeedKpi]


class FeedList(BaseModel):
    rows: list[FeedRow]
    targets: list[FeedTarget]


class FeedIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    goal_sheet_id: str
    kpi_code: str
    phase: str = 'MY'
    value: float | str


class SyncIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    phase: str = 'MY'


class SyncOut(BaseModel):
    self: int
    l1: int


@router.get('/achievements', response_model=FeedList)
def list_feed(_: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    return {'rows': feed_view.rows(db), 'targets': feed_view.targets(db)}


@router.post('/achievements', response_model=FeedList)
def add_feed(data: FeedIn, _: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    feed_view.record(db, data.goal_sheet_id, data.kpi_code, data.phase, data.value)
    return {'rows': feed_view.rows(db), 'targets': feed_view.targets(db)}


@router.post('/achievements/sync', response_model=SyncOut)
def run_sync(data: SyncIn, _: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    if data.phase not in feed_view.PHASES:
        raise RuleError('VALIDATION', 'Đợt là Mid-Year hoặc Year-End')
    return sync.run(db, data.phase)
