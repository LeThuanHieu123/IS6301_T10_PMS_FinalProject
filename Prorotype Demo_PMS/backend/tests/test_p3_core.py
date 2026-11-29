"""P3 core blocks: seed L0, clock + jobs, state machine, notifications (BR-32.1, PM-39), smoke scenario, spec_check."""
import datetime as dt

import pytest
from sqlalchemy import select

from app.core import clock, jobs, notifications, state_machine
from app.core.context import SYSTEM, Actor
from app.core.errors import RuleError, TransitionError
from app.data.access_tables import UserAccount
from app.data.seed.loader import EXPECTED_L0, count_l0
from app.data.system_tables import AuditLog, JobRun

D = dt.date


def test_seed_l0_counts(db):
    assert count_l0(db) == EXPECTED_L0 == {'org_unit': 7, 'department': 9, 'designation': 40, 'employee': 78, 'user_account': 62}   # v20: 40
    assert clock.today(db) == D(2026, 1, 1)


def test_clock_runs_each_day_once_in_order_and_never_back(db, monkeypatch):
    calls = []
    monkeypatch.setattr(jobs, '_REGISTRY', {})
    jobs.register(jobs.Job('T-REMIND', jobs.ORDER_REMIND, lambda s, d: calls.append(('remind', d)) or 0, 'P3'))
    jobs.register(jobs.Job('T-CYCLE', jobs.ORDER_CYCLE, lambda s, d: calls.append(('cycle', d)) or 1, 'P3'))
    jobs.advance_to(db, D(2026, 1, 3))
    assert calls == [('cycle', D(2026, 1, 2)), ('remind', D(2026, 1, 2)), ('cycle', D(2026, 1, 3)), ('remind', D(2026, 1, 3))]
    assert clock.today(db) == D(2026, 1, 3)
    assert jobs.run_day(db, D(2026, 1, 3)) == []                     # idempotent: already ran that day
    assert db.scalar(select(JobRun.affected).where(JobRun.job_code == 'T-CYCLE', JobRun.run_date == D(2026, 1, 2))) == 1
    with pytest.raises(RuleError):
        jobs.advance_to(db, D(2026, 1, 2))                           # forward only (reset-demo to go back)


def test_business_timestamp_uses_system_date(db):
    jobs.advance_to(db, D(2026, 3, 15))
    assert clock.now(db).date() == D(2026, 3, 15)


def test_state_machine_follows_spec(db):
    """Engine test with hand-made actors. It does not cover the INC-1 transitions (those need the 8.3 service and API)."""
    chr_actor = Actor(emp_code='EMP-003', roles=frozenset({'CHR'}))
    acc = db.get(UserAccount, 'quan.cm.022@growthgroup.demo')
    assert state_machine.transition(db, 'User Account', acc, acc.username, 'lock_account', chr_actor, 'CHR') == 'Locked'
    assert acc.status == 'Locked'
    log = db.scalars(select(AuditLog).where(AuditLog.entity_key == acc.username)).all()[-1]
    assert (log.from_status, log.to_status, log.actor_emp, log.biz_date) == ('Active', 'Locked', 'EMP-003', clock.today(db))
    with pytest.raises(TransitionError):                             # not in statuses.yaml
        state_machine.transition(db, 'User Account', acc, acc.username, 'lock_account', chr_actor, 'CHR')
    acc2 = db.get(UserAccount, 'bao.tq.002@growthgroup.demo')
    emp_actor = Actor(emp_code='EMP-022', roles=frozenset({'EMP'}))
    with pytest.raises(TransitionError):                             # actor of the transition is CHR, not EMP
        state_machine.transition(db, 'User Account', acc2, acc2.username, 'lock_account', emp_actor, 'EMP')
    new = UserAccount(username='x@demo', emp_code='EMP-001')
    assert state_machine.transition(db, 'User Account', new, new.username, 'create_account', chr_actor, 'CHR') == 'Active'


@pytest.mark.br('BR-32.1')
@pytest.mark.req('PM-39')
def test_system_sends_notifications_to_the_bell(db):
    n = notifications.send(db, ['EMP-022', 'EMP-022', 'EMP-020'], 'TEST_EVENT', 'Tiêu đề', 'Nội dung')
    assert n == 2                                                     # duplicates sent once
    box = notifications.inbox(db, 'EMP-022')
    assert box[0].title == 'Tiêu đề' and box[0].biz_date == clock.today(db) and box[0].read_at is None
    assert notifications.mark_read(db, 'EMP-022', box[0].id) is True
    assert notifications.mark_read(db, 'EMP-020', box[0].id) is False    # cannot touch someone else's notification
    assert SYSTEM.is_system


def test_spec_check_is_green():
    from app.core.spec_check import main
    assert main() == 0
