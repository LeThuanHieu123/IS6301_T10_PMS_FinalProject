"""Scenarios: always start from reset-demo, then run real service calls with the right actor and advance the clock
(design 04 §6). Direct writes are allowed only for external systems (HRMS mock, achievement feed).
Increments register their scenarios here (e.g. S-20260425 for TS-24, S-20260315 for TS-27)."""
import datetime as dt
from collections.abc import Callable
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.core import jobs
from app.data.db import SessionLocal
from app.data.seed.reset import reset_demo


@dataclass(frozen=True)
class Scenario:
    code: str
    title: str
    target_date: dt.date
    steps: Callable[[Session], None]
    owner: str
    group: str = 'standard'


_SCENARIOS: dict[str, Scenario] = {}


def register(s: Scenario) -> None:
    _SCENARIOS[s.code] = s


def all_scenarios() -> list[Scenario]:
    return sorted(_SCENARIOS.values(), key=lambda s: (s.target_date, s.code))


def run(code: str) -> dict:
    s = _SCENARIOS[code]
    reset_demo()
    with SessionLocal() as db:
        s.steps(db)
        log = jobs.advance_to(db, s.target_date)
        db.commit()
    return {'today': s.target_date.isoformat(), 'jobs': [(d.isoformat(), c, n) for d, c, n in log]}


def _smoke(db: Session) -> None:
    """P3 smoke scenario: nothing but the clock (checks reset + advance + job runner)."""


register(Scenario('S-SMOKE', 'Khói P3: reset rồi chạy đồng hồ tới 01/03/2026', dt.date(2026, 3, 1), _smoke, 'P3'))
