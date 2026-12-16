"""INC-8 scenarios (start from reset-demo; real service calls with Corporate HR EMP-004; brief INC-08 "INC-8" mục Dữ liệu):

S-NORM1212  12/12/2026: the steps of S-YELATE2026 up to 10/12 (C04 EMP-056 submits EMP-057, EMP-058), clock on 12/12:
            EMP-059 still waits for her L1, so pool C04 cannot be published yet (TS-32.2, first half).
S-NORM2026  17/12/2026, after S-YELATE2026: EMP-004 applies −15% to pool C01 with a reason; nothing published (TS-22.1 before
            publish; TS-14.1 goes on from here).
S-PUB2026   21/12/2026, after S-YELATE2026: every pool gets its suggested level (No Change when there is none) and is published
            (TS-22.1 after publish, TS-28.2, TS-34.3, TS-32.2 EMP-059 "Chưa có kết quả")."""
import datetime as dt

from sqlalchemy.orm import Session

from app.core import jobs, stamps
from app.scenarios.inc4_campus import actor_of
from app.scenarios.inc7b_yearend import ye_late_2026
from app.scenarios.registry import Scenario, register
from app.services.normalization import apply, board, calc, publish
from app.services.normalization import pool as P

CHR = 'EMP-004'
REASON_C01 = 'Campus đánh giá cao hơn bell curve chuẩn'
REASON_ALL = 'Theo mức gợi ý của campus'


def _late_until_1212(db: Session) -> None:
    ye_late_2026(db)                     # ends on 10/12 after EMP-056 submitted EMP-057, EMP-058
    jobs.advance_to(db, dt.date(2026, 12, 12))


def _c01_minus_15(db: Session) -> None:
    ye_late_2026(db)
    jobs.advance_to(db, dt.date(2026, 12, 17))
    me = actor_of(db, CHR)
    with stamps.acting(db, me):
        apply.apply_pool(db, me, _cycle(db, 'C01'), 'NL-M15', REASON_C01)


def _cycle(db: Session, org: str):
    return next(c for c in P.cycles_of_year(db, 2026) if c.org_code == org and c.status != 'Draft')


def publish_all(db: Session, year: int = 2026) -> None:
    """Every pool of the year in Normalization: its suggested level (No Change when none), then publish."""
    me = actor_of(db, CHR)
    with stamps.acting(db, me):
        for c in P.cycles_of_year(db, year):
            if c.status != 'Normalization':
                continue
            s = board.numbers(db, c)['suggested']
            apply.apply_pool(db, me, c, calc.level_code_of(s) if s is not None else 'NL-000', REASON_ALL)
            publish.publish(db, me, c)


def _publish_2026(db: Session) -> None:
    ye_late_2026(db)
    jobs.advance_to(db, dt.date(2026, 12, 21))
    publish_all(db)


register(Scenario('S-NORM1212', 'TS-32.2 ngày 12/12/2026: campus C04 còn EMP-059 chờ L1 nên chưa publish được; sau S-YE2026L1',
                  dt.date(2026, 12, 12), _late_until_1212, 'INC-8'))
register(Scenario('S-NORM2026', 'Chuẩn hóa ngày 17/12/2026: Corporate HR EMP-004 áp −15% cho campus C01, chưa publish (TS-22.1, '
                  'TS-14.1); sau S-YELATE2026', dt.date(2026, 12, 17), _c01_minus_15, 'INC-8'))
register(Scenario('S-PUB2026', 'Công bố ngày 21/12/2026: mọi campus áp mức gợi ý rồi publish (TS-22.1 sau publish, TS-28.2, TS-34.3, '
                  'TS-32.2); sau S-YELATE2026', dt.date(2026, 12, 21), _publish_2026, 'INC-8'))
