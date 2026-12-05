"""INC-5 sample data and roles (brief INC-05 AC-1, AC-9): the 2025 goal sheets of seed L3, S-GOAL2026 (decision 0020
B2), the real Employee rule against the interim one (plan section 4, design 04 §3), codes GS-<year>-<number> (DR-44),
DR-19 (switching PMS eligible off keeps the goal sheet and the role)."""
import datetime as dt

import pytest
from conftest import login
from inc5_helpers import CAHR_C01, go, goals_2026, interim_employee, lines, listing, sheet
from sqlalchemy import func, select

from app.core import clock
from app.core.roles import is_employee_role, roles_of
from app.data.access_tables import UserAccount
from app.data.config_tables import AppraisalCycle
from app.data.goal_tables import GoalSheet
from app.data.org_tables import Designation
from app.data.system_tables import Notification
from app.services.goal import build


def _count(db, year: int, status: str | None = None) -> int:
    q = select(func.count()).select_from(GoalSheet).join(AppraisalCycle, AppraisalCycle.id == GoalSheet.cycle_id) \
        .where(AppraisalCycle.appraisal_year == year)
    return db.scalar(q.where(GoalSheet.status == status) if status else q)


def test_seed_2025_goal_sheets(db):
    """decision 0009 F3: cycle 2025 (Closed) with the goals of the same 43 people (v20, DR-52), from the bản gốc of their template."""
    assert _count(db, 2025) == _count(db, 2025, 'Published') == 43           # seed L4 Mid-Year, L5 Year-End, L6 (INC-8) publish
    gs = sheet(db, 'EMP-022', 2025)
    assert (gs.goal_sheet_id, gs.template_code, gs.source_version) == ('GS-2025-022', 'TPL-TCH', 'TPL-TCH (C01, dữ liệu 2025)')
    assert gs.goal_submitted_by == 'EMP-022' and gs.goal_submitted_at.astimezone(clock.TZ).date() == dt.date(2025, 2, 25)  # 03/02 + 22
    assert all(x.rubric_viewed_at is not None for x in lines(db, gs).values())
    assert _count(db, 2026) == 0


@pytest.mark.req('DR-44@INC-5')
def test_goal_sheet_code_is_year_and_employee_number(db):
    assert build.sheet_code(db, 2026, 'EMP-022') == 'GS-2026-022'
    assert build.sheet_code(db, 2025, 'EMP-022') == 'GS-2025-022-02'       # taken: the system adds -02 (codes.yearly)


def test_real_employee_rule_gives_the_interim_roles_on_the_sample_data(db):
    """plan section 4: the same Employee role for the 62 accounts with both rules, at reset (CYC-2025 counts) and after the
    first Apply of 2026 (CYC-2026 counts)."""
    accounts = list(db.scalars(select(UserAccount)))
    assert len(accounts) == 62
    for acc in accounts:
        assert is_employee_role(db, acc.emp_code) == interim_employee(db, acc.emp_code), acc.emp_code
    goals_2026(db)
    for acc in accounts:
        assert is_employee_role(db, acc.emp_code) == interim_employee(db, acc.emp_code), acc.emp_code
    assert sum(is_employee_role(db, a.emp_code) for a in accounts) == 43


def test_s_goal2026_sample(client, db):
    """decision 0020 B2 / AC-1: 43 goal sheets on 14/01 (v20, DR-52), 40 submitted, EMP-022, EMP-031, EMP-032 still Assigned;
    campus parts of INC-4 are in the lines (REQ-001 C02 rubric COM-01, REQ-003 C04 KRA-03 COM-02 60 / COM-01 40)."""
    goals_2026(db)
    go(db, dt.date(2026, 3, 1))
    assert _count(db, 2026) == 43 and _count(db, 2026, 'Goal Submitted') == 40
    assert {gs.emp_code for gs in db.scalars(select(GoalSheet).where(GoalSheet.status == 'Assigned'))} == {'EMP-022', 'EMP-031', 'EMP-032'}
    assert _count(db, 2026, 'Exception') == 0
    c02 = sheet(db, 'EMP-039')
    assert c02.source_version == 'TPL-TCH v1 (C02, Applied)' and lines(db, c02)['COM-01'].rubric[0]['range_from'] == '4.6'
    c04 = lines(db, sheet(db, 'EMP-059'))
    assert (float(c04['COM-02'].weight_in_kra), float(c04['COM-01'].weight_in_kra)) == (60, 40)
    assert sheet(db, 'EMP-022').goal_due == dt.date(2026, 2, 28) and sheet(db, 'EMP-022').created_by == 'EMP-027'
    sent = db.scalar(select(func.count()).select_from(Notification).where(Notification.event_code == 'GOAL_ASSIGNED'))
    assert sent == 43
    rows = listing(client, login(client, CAHR_C01))
    assert rows['cycle'] == 'CYC-2026' and [c['code'] for c in rows['cycles']] == ['CYC-2026', 'CYC-2025']


@pytest.mark.req('DR-19')
def test_pms_eligible_off_keeps_the_given_goal_sheet_and_the_role(client, db):
    goals_2026(db)
    db.get(Designation, 'DES-NURSE').pms_eligible = 'N'                   # Corporate HR switches it off in 7.1
    db.flush()
    gs = sheet(db, 'EMP-032')
    assert gs.status == 'Assigned' and lines(db, gs)
    acc = db.scalar(select(UserAccount).where(UserAccount.emp_code == 'EMP-032'))
    assert 'EMP' in roles_of(db, acc)
