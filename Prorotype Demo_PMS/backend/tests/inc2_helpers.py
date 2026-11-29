"""Shared helpers of the INC-2 tests: TS accounts, policy form, opening the 2026 cycles like scenario S-CYC2026."""
import datetime as dt

from sqlalchemy import select

from app.core import jobs
from app.data.config_tables import AppraisalCycle
from app.scenarios.inc2_cycle import open_2026  # noqa: F401  (re-exported for the tests)

CHR = 'thao.bt.011@growthgroup.demo'          # EMP-011 Corporate HR (TS-21.4, TS-23.1, TS-30.1), campus phụ trách C04
CHR_ALL = 'tuan.lm.003@growthgroup.demo'      # EMP-003 Corporate HR, every campus
CHR_C01 = 'long.pd.004@growthgroup.demo'      # EMP-004 Corporate HR, campus phụ trách C01
CAHR_C01 = 'phuong.qt.027@growthgroup.demo'   # EMP-027 Campus HR C01 (TS-21.1, TS-21.2)
CAHR_C02 = 'thao.vp.041@growthgroup.demo'     # EMP-041 Campus HR C02
CAHR_C05 = 'anh.htm.069@growthgroup.demo'     # EMP-069 Campus HR C05
L1 = 'toan.pv.036@growthgroup.demo'           # EMP-036 Principal C02 (L1 only: Principal có PMS eligible = N từ v20)
EMP = 'quan.cm.022@growthgroup.demo'          # EMP-022 Teacher C01


def policy_form(**over) -> dict:
    """Valid form = POL-2027 of sheet Appraisal_Cycle A, plus a reason."""
    form = {'policy_name': 'Appraisal Policy 2027', 'description': None, 'appraisal_year': 2027,
            'campuses': ['C01', 'C02', 'C03', 'C04'], 'self_weight': 30, 'self_ext_max_days': 5,
            'l1_late_last_date': '2027-12-15', 'goal_lock_days': 30, 'goal_resubmit_days': 7, 'change_reason': 'Kiểm thử'}
    return {**form, **over}


def detail_form(d: dict, **over) -> dict:
    """Policy detail (API) back into a save form."""
    keys = ['policy_name', 'description', 'appraisal_year', 'campuses', 'self_weight', 'self_ext_max_days',
            'l1_late_last_date', 'goal_lock_days', 'goal_resubmit_days']
    return {**{k: d[k] for k in keys}, 'change_reason': 'Kiểm thử', **over}


def cycle(db, code: str, org: str) -> AppraisalCycle:
    return db.scalar(select(AppraisalCycle).where(AppraisalCycle.cycle_code == code, AppraisalCycle.org_code == org))


def go(db, day: dt.date):
    return jobs.advance_to(db, day)
