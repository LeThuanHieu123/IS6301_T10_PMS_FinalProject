"""Daily job (order 30, auto-reject at lock date, core/jobs.py): a request still Waiting Approval on the lock date of
its campus cycle is rejected by the system (BR-39.7, statuses.yaml lock_date_reached). Example TS-27.2 / the request of C03 (REQ-005):
C03 sends on 20/04/2026, nobody approves, on 02/05/2026 the system rejects it and tells the Campus HR of C03.
Picked by state (pending + lock date passed), so a jump of the demo clock over the lock date still catches it."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs
from app.data.campus_tables import CampusRequest
from app.services.campus import lock, review


def run(db: Session, day: dt.date) -> int:
    done = 0
    for r in db.scalars(select(CampusRequest).where(CampusRequest.status == 'Waiting Approval').order_by(CampusRequest.req_code)):
        cycle = lock.locked_cycle(db, r.cycle_id, day)          # the cycle of the request (v19)
        if cycle is not None:
            review.auto_reject(db, r, cycle)
            done += 1
    db.flush()
    return done


jobs.register(jobs.Job('campus_request_lock', jobs.ORDER_REJECT, run, 'INC-4'))
