"""Seed layer L1 (INC-2, CR-001 row 1), read from spec, never typed by hand:
  - 4 Appraisal Policies of sheet Appraisal_Cycle A, with their History versions;
  - the 5 cycles CYC-2025 of sheet Appraisal_Cycle B (Closed, POL-2025 fixed 02/01/2025);
  - the 18 notification types of docs/design/05 (all on, default schedules).
CYC-2026 is not seeded: Campus HR clones and activates it (TS-21.1, scenario S-CYC2026).

Version history (sample data): every policy has version 1 "Nạp từ master data mẫu"; POL-2026 also has the version the
xlsx describes (Data_Dictionary: version 2 "Tăng phần self lên 30%"), so version 1 of POL-2026 is the clone of
POL-2025 at 20 : 80. Milestones of CYC-2025 that sheet B does not give take the day / month of the 2026 milestones
(Data_Dictionary examples, sheet Appraisal_Cycle C) one year earlier; sheet B's own dates are checked against them.
"""
import datetime as dt
from decimal import Decimal

import yaml
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dates import goal_lock_date, parse_vn
from app.data.config_tables import AppraisalCycle, AppraisalPolicy, AppraisalPolicyCampus, AppraisalPolicyVersion, NotificationSetting
from app.data.seed.loader import rows
from app.data.stamp_columns import SEED_AT
from app.services.cycle.milestones import DATE_FIELDS, shift_year
from app.services.notify.catalog import TYPES
from app.services.policy.fields import values

TZ = dt.timezone(dt.timedelta(hours=7))
OWNER, NOTIFY_OWNER = 'EMP-011', 'EMP-004'           # Data_Dictionary examples (created_by, Notification updated_by)
SEED_REASON = 'Nạp từ master data mẫu'
LAST_SEED_DAY = dt.date(2025, 12, 15)                 # POL-2027 and POL-2027-C05 already exist on 01/01/2026
EXPECTED_L1 = {'appraisal_policy': 4, 'appraisal_cycle': 5, 'notification_setting': 23}   # v29: 23 types (DR-33)


def milestones_2026() -> dict[str, dt.date]:
    """Example dates of the Appraisal Cycle entity (Data_Dictionary), e.g. 'goal_deadline / my_start_date'."""
    dd = yaml.safe_load((settings.spec_dir / 'data_dictionary.yaml').read_text(encoding='utf-8'))['Appraisal Cycle']
    out = {}
    for f in dd:
        names = [n.strip() for n in f['field'].split('/')]
        examples = [e.strip() for e in str(f['example']).split(' / ')]
        for n, e in zip(names, examples, strict=False):
            if n in DATE_FIELDS:
                out[n] = parse_vn(e)
    return out


def _at(day: dt.date) -> dt.datetime:
    return dt.datetime.combine(day, dt.time(8, 0), TZ)


def _made(at: dt.datetime) -> dict:
    """Người / thời gian tạo, cập nhật of a seeded cycle: Corporate HR, a month before it starts (CR-015 mục 3)."""
    return {'created_by': OWNER, 'created_at': at, 'updated_by': OWNER, 'updated_at': at}


def _policies(db: Session) -> None:
    for c in rows('Appraisal_Cycle', r'POL-\d{4}(-C\d\d)?'):
        code, year = c[0], int(c[2])
        day = min(dt.date(year - 1, 12, 1), LAST_SEED_DAY)     # prepared in December, never after the demo start
        p = AppraisalPolicy(policy_code=code, policy_name=c[1], description=c[12] or None, appraisal_year=year,
                            self_weight=Decimal(c[4]) * 100, l1_weight=Decimal(c[5]) * 100, self_ext_max_days=int(c[6]),
                            l1_late_last_date=parse_vn(c[7]), goal_lock_days=int(c[8]), goal_resubmit_days=int(c[9]),
                            cloned_from=c[10] or None, is_active='Y' if c[11] == 'Active' else 'N', created_by=OWNER,
                            created_at=_at(day), updated_by=OWNER, updated_at=_at(day), version=1, change_reason=SEED_REASON)
        db.add(p)
        db.flush()
        for org in [x.strip() for x in c[3].split(',')]:
            db.add(AppraisalPolicyCampus(policy_code=code, org_code=org))
        db.flush()
        final = values(db, p)
        history = [(final, SEED_REASON)]
        if code == 'POL-2026':                                # Data_Dictionary: version 2 / Tăng phần self lên 30%
            history = [({**final, 'self_weight': 20, 'l1_weight': 80}, f'Clone từ {c[10]} ({SEED_REASON})'),
                       (final, 'Tăng phần self lên 30%')]
            p.version, p.change_reason, p.updated_at = 2, history[-1][1], _at(day + dt.timedelta(days=1))
        for i, (vals, reason) in enumerate(history, start=1):
            db.add(AppraisalPolicyVersion(policy_code=code, version=i, values=vals, change_reason=reason, saved_by=OWNER,
                                          biz_date=day + dt.timedelta(days=i - 1), biz_at=_at(day + dt.timedelta(days=i - 1))))
    db.flush()


def _cycles(db: Session) -> None:
    ref = milestones_2026()
    for c in rows('Appraisal_Cycle', r'CYC-\d{4}'):
        if c[10] != 'Closed':
            continue                                          # CYC-2026: built by Campus HR (TS-21.1)
        start = parse_vn(c[3])
        dates = {f: shift_year(d, start.year - 2026) for f, d in ref.items()}
        dates['start_date'], dates['end_date'] = start, parse_vn(c[4])
        policy = db.get(AppraisalPolicy, c[7])
        lock = goal_lock_date(dates['my_start_date'], policy.goal_lock_days)
        if dates['my_start_date'] != parse_vn(c[8]) or lock != parse_vn(c[9]):
            raise RuntimeError(f'{c[0]} {c[1]}: milestones differ from sheet Appraisal_Cycle B')
        db.add(AppraisalCycle(cycle_code=c[0], cycle_name=c[2], org_code=c[1], appraisal_year=start.year, cloned_from=c[5] or None,
                              policy_code=c[7], policy_fixed_at=_at(parse_vn(c[6])), goal_lock_date=lock, status=c[10], **dates,
                              **_made(_at(min(start - dt.timedelta(days=30), LAST_SEED_DAY)))))
    db.flush()


def _notifications(db: Session) -> None:
    for t in TYPES:
        db.add(NotificationSetting(event_code=t.code, enabled='Y', template=t.template, recipients=list(t.recipients),
                                   offset_days=list(t.offsets) if t.group == 'reminder' else None, updated_by=NOTIFY_OWNER, updated_at=SEED_AT))
    db.flush()


def seed_l1(db: Session) -> dict[str, int]:
    _policies(db)
    _cycles(db)
    _notifications(db)
    return {t: db.scalar(select(func.count()).select_from(m)) for t, m in
            (('appraisal_policy', AppraisalPolicy), ('appraisal_cycle', AppraisalCycle), ('notification_setting', NotificationSetting))}
