"""Shared helpers of the INC-6 tests (Mid-Year, brief INC-06): TS accounts, the Mid-Year state of 2026, API calls."""
import datetime as dt

from conftest import login  # noqa: F401  (re-exported)
from inc5_helpers import (  # noqa: F401  (re-exported)
    CAHR_C01,
    CAHR_C02,
    CAHR_C03,
    CHR_004,
    CHR_007,
    EMP_022,
    L1_020,
    L1_036,
    go,
    lines,
    sheet,
    told,
    username,
)

from app.scenarios.inc4_campus import requests_2026
from app.scenarios.inc5_goal import submit_as_employee

EMP_039 = 'nghia.pt.039@growthgroup.demo'      # EMP-039 Phan Trọng Nghĩa, Teacher C02 (TS-09.1)
EMP_038 = 'chau.hm.038@growthgroup.demo'       # EMP-038 Huỳnh Minh Châu, Senior Teacher C02 (TS-31.1)
EMP_040 = 'dung.vt.040@growthgroup.demo'       # EMP-040 Vũ Thùy Dung, Assistant Teacher C02 (TS-31.1)
L1_037 = 'huy.hg.037@growthgroup.demo'         # EMP-037 Hoàng Gia Huy, Coordinator C02, L1 of EMP-038/039/040
L1_046 = 'kiet.nt.046@growthgroup.demo'        # EMP-046 Ngô Tuấn Kiệt, Coordinator C03, L1 of EMP-047/048 (+ teacher A)
CAHR_C01_075 = 'tuyen.ltt.075@growthgroup.demo'  # EMP-075 Campus HR C01 (a goal sheet of a Campus HR, BR-36.9)
MY_OPEN = dt.date(2026, 6, 1)


def open_mid_year(db, day: dt.date = MY_OPEN) -> None:
    """2026 sample data up to the Mid-Year: goals of February, requests of March - April (S-REQ2026), then the clock to
    `day` (the cycle stage job moves CYC-2026 to Mid-Year on 01/06). EMP-022, EMP-031, EMP-032 are still Assigned."""
    requests_2026(db)
    go(db, day)


def submit_goals(db, emp_code: str) -> None:
    submit_as_employee(db, sheet(db, emp_code))


def block(client, h, gs_id: str) -> dict:
    r = client.get(f'/api/goal-sheets/{gs_id}/mid-year', headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def kpis(b: dict) -> dict[str, dict]:
    return {p['kpi_code']: p for k in b['kras'] for p in k['kpis']}


def suggest(client, h, gs_id: str, side: str, kpi: str, value):
    return client.post(f'/api/goal-sheets/{gs_id}/mid-year/suggest', json={'side': side, 'kpi_code': kpi, 'achievement': value}, headers=h)


def rows_from(client, h, b: dict, side: str, typed: dict | None = None, picks: dict | None = None) -> list[dict]:
    """A full set of lines for one side: the number already in the box (or `typed`, or the target), the level the
    backend suggests for it (or `picks` {kpi: (level, note)})."""
    typed, picks, out = typed or {}, picks or {}, []
    key = 'self' if side == 'Employee' else 'l1'
    for code, p in kpis(b).items():
        mine = p[key] or {}
        value = typed.get(code, mine.get('achievement') if mine.get('achievement') is not None else p['target'])
        r = suggest(client, h, b['goal_sheet_id'], side, code, value)
        assert r.status_code == 200, r.text
        level, note = picks.get(code, (r.json()['suggested'], None))
        out.append({'kpi_code': code, 'achievement': value, 'level': level, 'note': note})
    return out


def put_side(client, h, gs_id: str, side: str, rows: list[dict], revision: int, submit: bool = False):
    path = 'self' if side == 'Employee' else 'l1'
    url = f'/api/goal-sheets/{gs_id}/mid-year/{path}' + ('/submit' if submit else '')
    body = {'revision': revision, 'lines': rows}
    return client.post(url, json=body, headers=h) if submit else client.put(url, json=body, headers=h)


def rate(client, h, gs_id: str, side: str, typed: dict | None = None, picks: dict | None = None) -> dict:
    """Fill every KPI of one side with the suggestion and Submit; returns the block after."""
    b = block(client, h, gs_id)
    r = put_side(client, h, gs_id, side, rows_from(client, h, b, side, typed, picks), b['revision'], submit=True)
    assert r.status_code == 200, r.text
    return r.json()


def comment(client, h, gs_id: str, text: str, kpi: str | None = None):
    return client.post(f'/api/goal-sheets/{gs_id}/comments', json={'kpi_code': kpi, 'content': text}, headers=h)
