"""INC-7a demo data (brief INC-07 "INC-7a" Dữ liệu): S-YE2026 leaves the TS people open at Year-End, S-YEDUE2026 plays
TS-18.1 (two extensions, the Corporate HR extension of a Campus HR, the locks with 5B), all through the services."""
import datetime as dt

from inc7a_helpers import EMP_022, block, go, kpis, lines, login, sheet
from sqlalchemy import func, select

from app.data.goal_tables import GoalSheet
from app.scenarios.inc7a_yearend import ye_2026, ye_due_2026


def _count(db, status: str) -> int:
    return db.scalar(select(func.count()).select_from(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026', GoalSheet.status == status))


def test_s_ye2026_leaves_the_ts_people_open(client, db):
    ye_2026(db)
    go(db, dt.date(2026, 10, 15))
    waiting = {gs.emp_code for gs in db.scalars(select(GoalSheet).where(GoalSheet.cycle_code == 'CYC-2026', GoalSheet.status == 'MY Completed'))}
    assert waiting == {'EMP-022', 'EMP-023', 'EMP-027', 'EMP-074'}
    assert _count(db, 'YE Self-Rated') == 39
    b = block(client, login(client, EMP_022))
    assert kpis(b)['COM-03']['self']['achievement'] == 36 and 'save_self' in b['allowed_actions']     # TS-10.1 ready
    assert sheet(db, 'EMP-021').status == 'YE Self-Rated'


def test_s_yedue2026_plays_ts18_1(client, db):
    ye_due_2026(db)
    go(db, dt.date(2026, 11, 7))
    db.expire_all()
    got = {e: (sheet(db, e).status, sheet(db, e).self_due_date) for e in ('EMP-022', 'EMP-023', 'EMP-027', 'EMP-074')}
    assert got == {'EMP-022': ('YE Self-Missing', dt.date(2026, 11, 6)), 'EMP-023': ('YE Self-Rated', None),
                   'EMP-027': ('YE Self-Missing', None), 'EMP-074': ('YE Self-Missing', dt.date(2026, 11, 3))}
    assert (sheet(db, 'EMP-022').self_ext_by, sheet(db, 'EMP-074').self_ext_by) == ('EMP-027', 'EMP-004')
    assert lines(db, sheet(db, 'EMP-022'))['ACA-01'].ye_self_achievement == 80          # the draft stays under the 5B
