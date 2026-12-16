"""Demo tools: reset the demo data and jump to a ready-made scenario."""
from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.demo_clock import ClockOut
from app.api.demo_guard import demo_router
from app.core.auth import current_actor
from app.core.context import Actor
from app.core.errors import NotFound
from app.data.db import get_db, release
from app.data.seed.reset import reset_demo
from app.scenarios import registry

router = demo_router()


class ScenarioOut(BaseModel):
    code: str
    title: str
    target_date: str
    owner: str
    group: str = 'standard'


class ResetOut(BaseModel):
    layers: list[str]
    counts: dict[str, int]
    today: str


@router.post('/reset', response_model=ResetOut)
def reset(_: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    release(db)
    return reset_demo()


@router.get('/scenarios', response_model=list[ScenarioOut])
def scenarios():
    return [ScenarioOut(code=s.code, title=s.title, target_date=s.target_date.isoformat(), owner=s.owner, group=s.group)
            for s in registry.all_scenarios()]


@router.post('/scenarios/{code}', response_model=ClockOut)
def run_scenario(code: str, _: Actor = Depends(current_actor), db: Session = Depends(get_db)):
    if code not in {s.code for s in registry.all_scenarios()}:
        raise NotFound(f'Không có scenario {code}')
    release(db)
    return registry.run(code)
