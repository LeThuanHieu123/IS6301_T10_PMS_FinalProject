"""Demo tools: read the system clock and move it forward (runs the date jobs on the way)."""
import datetime as dt

from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.demo_guard import demo_router
from app.core import clock, jobs
from app.core.auth import current_actor
from app.core.context import Actor
from app.data.db import get_db

router = demo_router()


class ClockIn(BaseModel):
    date: dt.date


class ClockOut(BaseModel):
    today: str
    jobs: list[tuple[str, str, int]] = []


@router.get('/clock', response_model=ClockOut)
def get_clock(db: Session = Depends(get_db)):
    return ClockOut(today=clock.today(db).isoformat())


@router.post('/clock', response_model=ClockOut)
def advance(data: ClockIn, _: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    log = jobs.advance_to(db, data.date)
    return ClockOut(today=clock.today(db).isoformat(), jobs=[(d.isoformat(), c, n) for d, c, n in log])
