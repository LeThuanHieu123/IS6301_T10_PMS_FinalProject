"""Daily job (order 10, cycle status): move each cycle to the next stage on its own dates (statuses.yaml):
Active -> Mid-Year on my_start_date (01/06), Mid-Year -> Year-End on ye_start_date (01/10),
Year-End -> Normalization on norm_start (01/12) + tell Corporate HR once (NORMALIZATION_START, DR-26, Q-09).

Cycles are picked by status and date, so a jump of the demo clock over several dates still takes every step,
in order, each with its own audit line (actor System). Other planned 'from' dates do nothing (DR-21)."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs, state_machine
from app.core.context import SYSTEM
from app.data.config_tables import AppraisalCycle
from app.services.access.hr_people import corporate_hr_for_campus
from app.services.cycle.cycles import ENTITY, key
from app.services.notify.send import notify

STEPS = [   # (status now, date field, event)
    ('Active', 'my_start_date', 'date_my_start'),
    ('Mid-Year', 'ye_start_date', 'date_ye_start'),
    ('Year-End', 'norm_start', 'date_norm_start'),
]


def run(db: Session, day: dt.date) -> int:
    moved = 0
    for status, field, event in STEPS:
        due = list(db.scalars(select(AppraisalCycle).where(AppraisalCycle.status == status, getattr(AppraisalCycle, field) <= day)
                         .order_by(AppraisalCycle.id)))
        for c in due:
            state_machine.transition(db, ENTITY, c, key(c), event, SYSTEM, 'SYS')
            moved += 1
            if event == 'date_norm_start':
                notify(db, 'NORMALIZATION_START', corporate_hr_for_campus(db, c.org_code),
                       {'chu kỳ': c.cycle_code, 'campus': c.org_code}, link='/normalization')
        db.flush()
    return moved


jobs.register(jobs.Job('cycle_stage', jobs.ORDER_CYCLE, run, 'INC-2'))
