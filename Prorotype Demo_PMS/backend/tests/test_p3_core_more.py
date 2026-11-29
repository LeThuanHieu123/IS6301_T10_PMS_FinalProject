"""P3 core, more cases (G3 findings 4, 5, 6, 8, 13): strict spec cells, SYS actor, pseudo targets, system audit,
seed values against spec/raw, single-role menus, actions mechanism, error format."""
import json

import pytest
from sqlalchemy import select

from app.core import actions, jobs, state_machine
from app.core.config import settings
from app.core.context import SYSTEM, Actor
from app.core.errors import Forbidden, RuleError, TransitionError
from app.core.spec import SpecError, get_spec, parse_cell, parse_row
from app.data.access_tables import UserAccount
from app.data.org_tables import Department, Designation, Employee
from app.data.system_tables import AuditLog, JobRun


@pytest.mark.parametrize('bad', ['R/allxyz', 'CC/self', 'R/ team', 'Xem/all', 'R/campus(mọi lúc)'])
def test_malformed_cells_are_refused(bad):
    with pytest.raises(SpecError):
        parse_cell(bad, 'PM-99.CHR')


def test_unknown_key_and_bad_sys_cell_are_refused():
    with pytest.raises(SpecError):
        parse_row({'id': 'PM-99', 'key': 'x | y', 'owner': 'P3', 'CHRR': 'R/all'})
    with pytest.raises(SpecError):
        parse_row({'id': 'PM-99', 'key': 'x | y', 'owner': 'P3', 'SYS': 'X/all'})


def test_sys_actor_is_reserved_for_the_system(db):
    acc = db.get(UserAccount, 'quan.cm.022@growthgroup.demo')
    user = Actor(emp_code='EMP-022', roles=frozenset({'EMP'}))
    with pytest.raises(TransitionError):
        state_machine.transition(db, 'User Account', acc, acc.username, 'employee_inactive', user, 'SYS')
    with pytest.raises(TransitionError):
        state_machine.transition(db, 'User Account', acc, acc.username, 'lock_account', SYSTEM, 'CHR')


@pytest.mark.br('BR-32.1')
def test_system_task_runs_as_system_and_is_logged(db, monkeypatch):
    acc = db.get(UserAccount, 'quan.cm.022@growthgroup.demo')
    state_machine.transition(db, 'User Account', acc, acc.username, 'employee_inactive', SYSTEM, 'SYS')
    log = db.scalars(select(AuditLog).where(AuditLog.entity_key == acc.username)).all()[-1]
    assert (log.actor_emp, log.actor_role, log.to_status) == (None, 'SYS', 'Locked')
    monkeypatch.setattr(jobs, '_REGISTRY', {})
    jobs.register(jobs.Job('T-LOG', jobs.ORDER_LOCK, lambda s, d: 3, 'P3'))
    jobs.run_day(db, jobs.clock.today(db))
    assert db.scalar(select(JobRun.affected).where(JobRun.job_code == 'T-LOG')) == 3


def test_pseudo_target_needs_the_real_status(db):
    class Obj:
        status = 'Waiting Approval'
    cahr = Actor(emp_code='EMP-027', roles=frozenset({'CAHR'}))
    with pytest.raises(TransitionError):
        state_machine.transition(db, 'Campus Template', Obj(), 'TPL-X+C01', 'withdraw_request', cahr, 'CAHR')
    with pytest.raises(TransitionError):        # not a status the request could have been sent from
        state_machine.transition(db, 'Campus Template', Obj(), 'TPL-X+C01', 'withdraw_request', cahr, 'CAHR', resolved='Revoked')
    o = Obj()
    assert state_machine.transition(db, 'Campus Template', o, 'TPL-X+C01', 'withdraw_request', cahr, 'CAHR', resolved='Applied') == 'Applied'
    assert o.status == 'Applied'
    assert db.scalars(select(AuditLog.to_status).where(AuditLog.entity_key == 'TPL-X+C01')).all()[-1] == 'Applied'


def test_seed_values_match_spec_raw(db):
    raw_rows = json.loads((settings.spec_dir / 'raw' / 'xlsx_Employee.json').read_text(encoding='utf-8'))
    raw = [r['cells'] + [''] * 15 for r in raw_rows if r['key'].startswith('EMP-')]
    names = {d.name_en: d.designation_code for d in db.scalars(select(Designation))}
    depts = {d.dept_name: d.dept_code for d in db.scalars(select(Department))}
    for c in raw:
        e = db.get(Employee, c[0])
        got = (e.full_name, e.work_email, e.org_code, e.dept_code, e.designation_code, e.team or '', e.reports_to or '',
               e.functional_manager or '', e.backup_resource or '', e.status)
        assert got == (c[1], c[2].lower(), c[3], depts[c[4]], names[c[5]], c[7], c[8], c[10], c[11], c[13]), c[0]
        assert db.get(Designation, e.designation_code).employee_category == c[6]     # BR-31.1: category from designation


def test_menu_for_each_single_role():
    spec = get_spec()

    def ids(roles):
        return [m['id'] for m in spec.menu_for(roles)]
    assert ids({'CHR'}) == ['MN-1.1', 'MN-2.1', 'MN-2.2', 'MN-3', 'MN-4', 'MN-7.1', 'MN-7.2', 'MN-8.1', 'MN-8.2', 'MN-8.3', 'MN-8.4']
    assert ids({'CAHR'}) == ['MN-1.1', 'MN-2.1', 'MN-2.2', 'MN-3', 'MN-7.1', 'MN-7.2', 'MN-8.1', 'MN-8.2', 'MN-8.3', 'MN-8.4']  # CR-010, CR-024
    assert ids({'L1'}) == ['MN-1.1', 'MN-3', 'MN-5', 'MN-7.1', 'MN-7.2', 'MN-8.4']        # 8.4 read only (v21, CR-024)
    assert ids({'EMP'}) == ['MN-1.1', 'MN-3', 'MN-6', 'MN-7.1', 'MN-7.2', 'MN-8.4']
    assert ids(set()) == ['MN-1.1', 'MN-7.1']                       # no role: Q-18 / DR-32 (v9.3)


def test_new_login_with_locked_account_is_refused(client, db):
    db.get(UserAccount, 'quan.cm.022@growthgroup.demo').status = 'Locked'
    db.flush()
    r = client.post('/api/auth/login', json={'username': 'quan.cm.022@growthgroup.demo', 'password': settings.demo_password})
    assert r.status_code == 401 and r.json()['code'] == 'AUTH'


def test_actions_show_exactly_what_the_api_accepts(db):
    """Same pick + guard for allowed_actions and ensure (G3 finding 13)."""
    def guard(_db, _actor, _g, obj):
        return ('BR-99.1', 'đã khóa') if obj['locked'] else None
    submit = actions.Action('submit', 'PM-17', 'X', guard, own_appraisal=True)
    view = actions.Action('view', 'PM-17', 'R')
    l1_emp = Actor(emp_code='EMP-020', roles=frozenset({'L1', 'EMP'}))
    mine, locked = {'locked': False}, {'locked': True}
    assert actions.allowed_actions(db, l1_emp, [submit, view], mine, {'self'}) == ['submit']
    assert actions.allowed_actions(db, l1_emp, [submit, view], mine, {'team'}) == ['view']
    assert actions.ensure(db, l1_emp, submit, mine, {'self'}).role == 'EMP'
    with pytest.raises(RuleError):
        actions.ensure(db, l1_emp, submit, locked, {'self'})
    with pytest.raises(Forbidden):
        actions.ensure(db, l1_emp, submit, mine, {'team'})


def test_unknown_route_has_error_code(client):
    r = client.get('/api/nope')
    assert r.status_code == 404 and r.json()['code'] == 'NOT_FOUND'
