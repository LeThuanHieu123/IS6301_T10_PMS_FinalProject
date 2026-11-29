"""Shared helpers of the INC-4 tests (bản campus): TS accounts of sheet Local_Config_CR, proposal forms, API calls."""
import datetime as dt

from app.core import jobs
from app.scenarios.inc3_library import publish_2026  # noqa: F401  (re-exported)
from app.scenarios.inc4_campus import campus_2026, form_of, lowered_com01, requests_2026  # noqa: F401  (re-exported)

CAHR_C01 = 'phuong.qt.027@growthgroup.demo'      # EMP-027 Campus HR C01 (TS-24.1, TS-26.1)
CAHR_C01_B = 'anh.ttn.074@growthgroup.demo'      # EMP-074 second Campus HR of C01 (DR-05)
CAHR_C02 = 'thao.vp.041@growthgroup.demo'        # EMP-041 Campus HR C02 (REQ-001)
CAHR_C03 = 'nhung.th.050@growthgroup.demo'       # EMP-050 Campus HR C03 (REQ-005)
CAHR_C04 = 'han.tn.060@growthgroup.demo'         # EMP-060 Campus HR C04 (REQ-002, REQ-003, TS-06.2)
CAHR_C05 = 'anh.htm.069@growthgroup.demo'        # EMP-069 Campus HR C05 (REQ-004)
CHR_007 = 'nam.pv.007@growthgroup.demo'          # EMP-007 Corporate HR, approved REQ-001
CHR_011 = 'thao.bt.011@growthgroup.demo'         # EMP-011 Corporate HR, rejected REQ-002, revokes in TS-24.1
CHR_012 = 'huong.dt.012@growthgroup.demo'        # EMP-012 Corporate HR, approved REQ-003
CHR_004 = 'long.pd.004@growthgroup.demo'         # EMP-004 Corporate HR, publishes
L1 = 'toan.pv.036@growthgroup.demo'              # EMP-036 Principal C02 (L1 only: Principal có PMS eligible = N từ v20)


def go(db, day: dt.date):
    return jobs.advance_to(db, day)


def detail(client, h, code: str) -> dict:
    r = client.get(f'/api/templates/{code}', headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def campus(client, h, code: str) -> dict:
    return detail(client, h, code)['campus']


def content_of(d: dict) -> dict:
    """Template detail (API) as a content for form_of (weights back to text)."""
    return {'kras': [{'kra_code': k['kra_code'], 'kra_weight': str(k['kra_weight']),
                      'kpis': [{'kpi_code': p['kpi_code'], 'weight_in_kra': str(p['weight_in_kra'])} for p in k['kpis']]}
                     for k in d['kras']]}


def propose(client, h, code: str, org: str, form: dict, rev: int, check: bool = False, note: str | None = None):
    return client.post(f'/api/templates/{code}/campus/{org}/proposal', json={**form, 'revision': rev, 'check': check, 'note': note},
                       headers=h)


def apply(client, h, code: str, org: str, mode: str, rev: int):
    return client.post(f'/api/templates/{code}/campus/{org}/apply', json={'mode': mode, 'revision': rev}, headers=h)


def version(client, h, code: str, org: str, keep: list[str], rev: int, check: bool = False):
    return client.post(f'/api/templates/{code}/campus/{org}/version', json={'keep': keep, 'revision': rev, 'check': check}, headers=h)


def levels(d: dict, code: str) -> list[dict]:
    p = next(p for k in d['kras'] for p in k['kpis'] if p['kpi_code'] == code)
    return [{'level_code': lv['level_code'], 'enabled': lv['enabled'] == 'Y', 'range_from': lv['range_from'],
             'description': lv['description']} for lv in p['rubric']]
