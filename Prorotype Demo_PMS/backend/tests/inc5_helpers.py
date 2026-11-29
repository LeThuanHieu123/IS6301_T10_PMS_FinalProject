"""Shared helpers of the INC-5 tests (menu 3): TS accounts, API calls, and the interim Employee rule of P3 - INC-4 kept
only here to check that the real rule gives the same roles on the sample data (plan section 4)."""
import datetime as dt

from sqlalchemy import and_, exists, select
from sqlalchemy.orm import aliased

from app.core import jobs
from app.data.access_tables import UserAccount
from app.data.goal_tables import GoalLine, GoalSheet
from app.data.org_tables import Designation, Employee, OrgUnit
from app.data.system_tables import Notification
from app.data.template_tables import TemplateDesignation
from app.scenarios.inc4_campus import campus_2026, requests_2026  # noqa: F401  (re-exported)
from app.scenarios.inc5_goal import goals_2026, nas_v2, reapply_2026, submit_as_employee  # noqa: F401  (re-exported)

CAHR_C01 = 'phuong.qt.027@growthgroup.demo'      # EMP-027 Campus HR C01 (TS-27.1, TS-37.1)
CAHR_C01_B = 'anh.ttn.074@growthgroup.demo'      # EMP-074 Campus HR C01
CAHR_C02 = 'thao.vp.041@growthgroup.demo'        # EMP-041 Campus HR C02 (Campus HR + Employee)
CAHR_C03 = 'nhung.th.050@growthgroup.demo'       # EMP-050 Campus HR C03 (TS-08.1, TS-35.1)
CAHR_C05 = 'anh.htm.069@growthgroup.demo'        # EMP-069 Campus HR C05 (TS-08.1, TS-08.2)
CHR_004 = 'long.pd.004@growthgroup.demo'         # EMP-004 Corporate HR (publish, designations of a template)
CHR_007 = 'nam.pv.007@growthgroup.demo'          # EMP-007 Corporate HR (creates accounts, TS-35.1)
CHR_011 = 'thao.bt.011@growthgroup.demo'         # EMP-011 Corporate HR (revoke / delete TPL-TCH, TS-24.2)
EMP_022 = 'quan.cm.022@growthgroup.demo'         # EMP-022 Cao Minh Quân, Teacher C01 (Submit)
L1_020 = 'thu.lt.020@growthgroup.demo'           # EMP-020 Coordinator C01, L1 of EMP-021/022/023
L1_036 = 'toan.pv.036@growthgroup.demo'          # EMP-036 Principal C02 (L1 only: Principal có PMS eligible = N từ v20)


def go(db, day: dt.date):
    return jobs.advance_to(db, day)


def username(db, emp_code: str) -> str:
    return db.scalar(select(UserAccount.username).where(UserAccount.emp_code == emp_code))


def sheet(db, emp_code: str, year: int = 2026) -> GoalSheet:
    return db.scalar(select(GoalSheet).where(GoalSheet.emp_code == emp_code, GoalSheet.cycle_code == f'CYC-{year}'))


def lines(db, gs: GoalSheet) -> dict[str, GoalLine]:
    return {x.kpi_code: x for x in db.scalars(select(GoalLine).where(GoalLine.goal_sheet_id == gs.goal_sheet_id))}


def listing(client, h, cycle: str | None = None) -> dict:
    r = client.get('/api/goal-sheets' + (f'?cycle={cycle}' if cycle else ''), headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def detail(client, h, gs_id: str) -> dict:
    r = client.get(f'/api/goal-sheets/{gs_id}', headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def apply_template(client, h, code: str, org: str, mode: str = 'follow', check: bool = False):
    """The Campus HR presses Apply at menu 2.2; the system gives goals across the campus (v19, decision 0022 B1)."""
    rev = client.get(f'/api/templates/{code}', headers=h).json()['campus']['revision']
    return client.post(f'/api/templates/{code}/campus/{org}/apply', json={'mode': mode, 'revision': rev, 'check': check}, headers=h)


def apply_all_new(client, h, org: str) -> None:
    """The Campus HR presses Apply on every template still New at his campus (14/01 of the sample data)."""
    for t in client.get('/api/templates', headers=h).json()['rows']:
        if t['status'] == 'New':
            r = apply_template(client, h, t['template_code'], org)
            assert r.status_code == 200, r.text


def people_of(db, org: str, template: str) -> list[str]:
    """People of the template at the campus who are given goals (BR-13.1: Active, PMS eligible, account)."""
    from app.services.goal import assign
    codes = set(db.scalars(select(TemplateDesignation.designation_code).where(TemplateDesignation.template_code == template)))
    return [e.emp_code for e in db.scalars(select(Employee).where(Employee.org_code == org).order_by(Employee.emp_code))
            if e.designation_code in codes and assign.eligible(db, e)]


def told(db, code: str) -> list[Notification]:
    return list(db.scalars(select(Notification).where(Notification.event_code == code).order_by(Notification.id)))


def view_all(client, h, d: dict) -> None:
    for k in d['kras']:
        for p in k['kpis']:
            assert client.post(f'/api/goal-sheets/{d["goal_sheet_id"]}/rubric-viewed', json={'kpi_code': p['kpi_code']},
                               headers=h).status_code == 200


def redesignate(client, h, code: str, add: tuple[str, ...] = (), remove: tuple[str, ...] = ()) -> dict:
    """Corporate HR changes the designations of a Published template: revoke, save, publish again (BR-38.2, DR-20)."""
    from inc3_helpers import form_of
    d = client.get(f'/api/templates/{code}', headers=h).json()
    assert client.post(f'/api/templates/{code}/revoke', json={'revision': d['revision'], 'reason': 'Sửa chức danh áp dụng'},
                       headers=h).status_code == 200
    d = client.get(f'/api/templates/{code}', headers=h).json()
    codes = sorted((set(d['designation_codes']) | set(add)) - set(remove))
    d = client.put(f'/api/templates/{code}', json=form_of(d, designation_codes=codes), headers=h)
    assert d.status_code == 200, d.text
    p = client.post(f'/api/templates/{code}/publish', json={'revision': d.json()['revision']}, headers=h)
    assert p.status_code == 200, p.text
    return p.json()


def interim_employee(db, emp_code: str) -> bool:
    """Interim rule of P3 - INC-4 (design 04 §3): account Active, employee Active, designation PMS eligible, at a campus."""
    e = aliased(Employee)
    clause = and_(e.status == 'Active',
                  exists(select(UserAccount.username).where(UserAccount.emp_code == e.emp_code, UserAccount.status == 'Active')),
                  exists(select(Designation.designation_code).where(Designation.designation_code == e.designation_code,
                                                                    Designation.pms_eligible == 'Y')),
                  exists(select(OrgUnit.org_code).where(OrgUnit.org_code == e.org_code, OrgUnit.org_type == 'Campus')))
    return bool(db.scalar(select(exists(select(e.emp_code).where(e.emp_code == emp_code, clause)))))
