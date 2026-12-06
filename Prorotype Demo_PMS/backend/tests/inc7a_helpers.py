"""Shared helpers of the INC-7a tests (Year-End, employee side; brief INC-07 "INC-7a"): TS accounts, the Year-End state of
2026, API calls of the Year-End block, the extension and the files."""
import base64
import datetime as dt

from conftest import login  # noqa: F401  (re-exported)
from inc5_helpers import (  # noqa: F401  (re-exported)
    CAHR_C01,
    CAHR_C01_B,
    CHR_004,
    EMP_022,
    L1_020,
    go,
    lines,
    sheet,
    told,
    username,
)

from app.scenarios.inc4_campus import requests_2026

EMP_023 = 'van.tt.023@growthgroup.demo'        # EMP-023 Tạ Thị Vân, Assistant Teacher C01, TPL-AST: 1A off on ACA-02 (TS-05.2)
EMP_038 = 'chau.hm.038@growthgroup.demo'       # EMP-038 Huỳnh Minh Châu C02, flag Mid-Year chưa hoàn tất (TS-31.2)
EMP_040 = 'dung.vt.040@growthgroup.demo'       # EMP-040 Vũ Thùy Dung C02 (TS-31.2)
GS_022 = 'GS-2026-022'
YE_OPEN = dt.date(2026, 10, 1)


def open_year_end(db, day: dt.date = YE_OPEN) -> None:
    """2026 sample data up to Year-End: goals of February, requests of March - April (S-REQ2026), then the clock to `day`.
    Nobody rated Mid-Year, so on 01/08 the system closed Mid-Year: every goal sheet MY Completed with the flag
    "Mid-Year chưa hoàn tất" (BR-43.4, BR-43.6); on 01/10 the cycles move to Year-End."""
    requests_2026(db)
    go(db, day)


def block(client, h, gs_id: str = GS_022) -> dict:
    r = client.get(f'/api/goal-sheets/{gs_id}/year-end', headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def kpis(b: dict) -> dict[str, dict]:
    return {p['kpi_code']: p for k in b['kras'] for p in k['kpis']}


def suggest(client, h, gs_id: str, kpi: str, value):
    return client.post(f'/api/goal-sheets/{gs_id}/year-end/suggest', json={'side': 'Employee', 'kpi_code': kpi, 'achievement': value}, headers=h)


def rows_from(client, h, b: dict, typed: dict | None = None, picks: dict | None = None) -> list[dict]:
    """Every KPI of the employee side: the number in the box (or `typed`, or the target), the suggested level (or `picks`)."""
    typed, picks, out = typed or {}, picks or {}, []
    for code, p in kpis(b).items():
        mine = p['self'] or {}
        value = typed.get(code, mine.get('achievement') if mine.get('achievement') is not None else p['target'])
        r = suggest(client, h, b['goal_sheet_id'], code, value)
        assert r.status_code == 200, r.text
        level, note = picks.get(code, (r.json()['suggested'], None))
        out.append({'kpi_code': code, 'achievement': value, 'level': level, 'note': note})
    return out


def put_self(client, h, gs_id: str, rows: list[dict], revision: int | None, submit: bool = False):
    url = f'/api/goal-sheets/{gs_id}/year-end/self' + ('/submit' if submit else '')
    body = {'revision': revision, 'lines': rows}
    return client.post(url, json=body, headers=h) if submit else client.put(url, json=body, headers=h)


BOXES_YE = {'achievements': 'Thành tích cả năm mẫu', 'strengths': 'Điểm mạnh mẫu', 'challenges': 'Khó khăn mẫu',
            'improvements': 'Cần cải thiện mẫu', 'action_plan': 'Kế hoạch năm tới mẫu'}


def fill_summary(client, h, gs_id: str, side: str = 'Employee', boxes: dict | None = None) -> dict:
    """BR-47.5 (CR-030): the five nhận xét tổng kết of one side are required for its Year-End Submit. Those already written
    keep their text; the empty ones get the sample text (or `boxes`). Returns the block after."""
    b = block(client, h, gs_id)
    had = b['summary']['self' if side == 'Employee' else 'l1'] or {}
    text = {k: had.get(k) or v for k, v in {**BOXES_YE, **(boxes or {})}.items()}
    path = 'self' if side == 'Employee' else 'l1'
    r = client.put(f'/api/goal-sheets/{gs_id}/year-end/{path}/summary', json={'revision': b['revision'], **text}, headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def rate_self(client, h, gs_id: str = GS_022, typed: dict | None = None, picks: dict | None = None) -> dict:
    """Fill every KPI with the suggestion and the five nhận xét tổng kết, Submit the Year-End self rating; returns the block."""
    fill_summary(client, h, gs_id, 'Employee')
    b = block(client, h, gs_id)
    r = put_self(client, h, gs_id, rows_from(client, h, b, typed, picks), b['revision'], submit=True)
    assert r.status_code == 200, r.text
    return r.json()


def feed(client, h, gs_id: str, kpi: str, value, phase: str = 'YE'):
    """The outside system sends a number (Demo tools), then the Year-End sync copies it into the boxes (BR-18.1)."""
    r = client.post('/api/demo/achievements', json={'goal_sheet_id': gs_id, 'kpi_code': kpi, 'phase': phase, 'value': value}, headers=h)
    assert r.status_code == 200, r.text
    r = client.post('/api/demo/achievements/sync', json={'phase': phase}, headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def extend(client, h, gs_id: str, due: str, reason: str | None = 'Nghỉ ốm 3 ngày, có giấy', revision: int | None = None):
    """PM-23: the Campus HR (or the Corporate HR on a goal sheet of a Campus HR) moves the self-rating due date."""
    if revision is None:                        # a person who may not open the goal sheet sends none (refused anyway)
        revision = client.get(f'/api/goal-sheets/{gs_id}', headers=h).json().get('revision')
    return client.post(f'/api/goal-sheets/{gs_id}/year-end/extend', json={'revision': revision, 'due_date': due, 'reason': reason}, headers=h)


def upload(client, h, gs_id: str, name: str = 'minh_chung.pdf', kpi: str | None = 'ACA-01', data: bytes = b'%PDF-1.4 minh chung'):
    return client.post(f'/api/goal-sheets/{gs_id}/year-end/attachments', headers=h, json={
        'kpi_code': kpi, 'side': 'Employee', 'file_name': name, 'content_base64': base64.b64encode(data).decode()})


def save_summary(client, h, gs_id: str, revision: int | None, **boxes):
    return client.put(f'/api/goal-sheets/{gs_id}/year-end/self/summary', json={'revision': revision, **boxes}, headers=h)
