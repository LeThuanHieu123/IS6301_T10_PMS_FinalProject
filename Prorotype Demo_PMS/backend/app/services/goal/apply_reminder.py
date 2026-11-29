"""Daily job (order 40, reminders, core/jobs.py): while employees of a campus wait because their template is not Applied
at the campus (waiting.py), its Campus HR are reminded on the days of the 8.4 setting TEMPLATE_APPLY_REMINDER, counted
from the hạn nộp mục tiêu of the cycle (default 3 days before, the day, 7 and 14 days after; BR-39.12, decision 0023 B2).
Nothing after the Mid-Year close (no more goals given, BR-13.3) or once everybody has a goal sheet.
Example: CYC-2026 C03 (hạn 28/02/2026), TPL-NAS not Applied -> the Campus HR of C03 on 25/02, 28/02, 07/03 and 14/03:
"Còn 2 nhân viên ở C03 chưa được giao mục tiêu CYC-2026 vì template chưa Apply: TPL-NAS (2). Bấm Apply ở menu 2.2 …"."""
import datetime as dt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import jobs
from app.data.config_tables import AppraisalCycle, NotificationSetting
from app.services.access.hr_people import campus_hr
from app.services.goal import cycles, waiting
from app.services.notify.schedule import is_reminder_day
from app.services.notify.send import notify

CODE = 'TEMPLATE_APPLY_REMINDER'


def run(db: Session, day: dt.date) -> int:
    setting = db.get(NotificationSetting, CODE)
    offsets = list(setting.offset_days or []) if setting else []
    q = select(AppraisalCycle).where(AppraisalCycle.status.in_(cycles.OPEN_FOR_GOALS)).order_by(AppraisalCycle.org_code)
    sent = 0
    for c in db.scalars(q):
        if not is_reminder_day(c.goal_deadline, offsets, day):
            continue
        found = waiting.by_template(db, c)
        if not found:
            continue
        total = sum(len(x) for x in found.values())
        values = {'số người': str(total), 'campus': c.org_code, 'chu kỳ': c.cycle_code,
                  'template': ', '.join(f'{code} ({len(x)})' for code, x in found.items()), 'ngày đóng': f'{c.my_close_date:%d/%m/%Y}'}
        sent += notify(db, CODE, campus_hr(db, c.org_code), values, '/library/templates') > 0
    db.flush()
    return sent


jobs.register(jobs.Job('template_apply_reminder', jobs.ORDER_REMIND, run, 'INC-5'))
