"""Shared helpers of the INC-1 tests: demo accounts by role, the xlsx Employee sheet, org chart walking."""
import json

from sqlalchemy import select

from app.core.config import settings
from app.data.access_tables import UserAccount

USERS = {   # from xlsx User_Account
    'CHR': 'tuan.lm.003@growthgroup.demo',          # EMP-003 Corporate HR, every campus
    'CHR_C02': 'nam.pv.007@growthgroup.demo',       # EMP-007 Corporate HR, assigned campus C02 (TS-16.1)
    'CHR_C04': 'thao.bt.011@growthgroup.demo',      # EMP-011 Corporate HR, assigned campus C04
    'CAHR_C01': 'phuong.qt.027@growthgroup.demo',   # EMP-027 Campus HR + Employee, C01
    'CAHR_C02': 'thao.vp.041@growthgroup.demo',     # EMP-041 Campus HR + Employee, C02
    'L1_C02': 'toan.pv.036@growthgroup.demo',       # EMP-036 Principal C02 (L1 only: Principal có PMS eligible = N từ v20)
    'L1_037': 'huy.hg.037@growthgroup.demo',        # EMP-037 Segment Coordinator C02 (TS-33)
    'EMP_C02': 'dung.vt.040@growthgroup.demo',      # EMP-040 Assistant Teacher C02
    'EMP_C01': 'quan.cm.022@growthgroup.demo',      # EMP-022 Teacher C01
    'DIR_HQ': 'bao.tq.002@growthgroup.demo',        # EMP-002 Director, Academics (HQ; no role since v20: his 5 Principals are not appraised, DR-52)
    'NO_ROLE': 'long.pd.004@growthgroup.demo',      # EMP-004 Corporate HR; loses the role in the DR-32 test
}


def raw_employees() -> list[list[str]]:
    """Data rows of the xlsx Employee sheet (answer key for panel / directory tests)."""
    data = json.loads((settings.spec_dir / 'raw' / 'xlsx_Employee.json').read_text(encoding='utf-8'))
    return [r['cells'] + [''] * 20 for r in data if r['cells'] and r['cells'][0].startswith('EMP-')]


def username_of(db, emp_code: str) -> str | None:
    return db.scalar(select(UserAccount.username).where(UserAccount.emp_code == emp_code))


def walk(nodes, parent=None):
    """Yield (node, parent node) over an org chart response."""
    for n in nodes:
        yield n, parent
        yield from walk(n['children'], n)


def people(chart) -> set[str]:
    return {n['emp_code'] for n, _ in walk(chart['roots']) if n['kind'] == 'person'}
