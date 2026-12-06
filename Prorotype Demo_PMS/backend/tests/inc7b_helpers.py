"""Shared helpers of the INC-7b tests (Year-End, L1 side and the score; brief INC-07 "INC-7b"): TS accounts, the Year-End
state of 2026 with the self ratings done, API calls of the L1 side, the talk L1 ↔ HR."""
import base64
import datetime as dt

from inc6_helpers import CAHR_C01_075, CHR_007, EMP_039, L1_036, L1_037  # noqa: F401  (re-exported)
from inc7a_helpers import (  # noqa: F401  (re-exported)
    CAHR_C01,
    CAHR_C01_B,
    CHR_004,
    EMP_022,
    EMP_023,
    EMP_038,
    GS_022,
    L1_020,
    block,
    fill_summary,
    go,
    kpis,
    lines,
    login,
    rate_self,
    sheet,
    told,
    username,
)

from app.scenarios import yearend_l1_steps as steps
from app.scenarios.inc7a_yearend import ye_2026
from app.scenarios.inc7b_yearend import rate_022, sample_022


def year_end_2026(db, day: dt.date = dt.date(2026, 10, 15)) -> None:
    """S-YE2026: Year-End open, everybody self-rated except EMP-022, EMP-023, EMP-027, EMP-074; the clock at `day`."""
    ye_2026(db)
    go(db, day)


def self_022(db) -> None:
    """EMP-022 self-rates with the numbers and levels of Sample_Calculation (COM-03 = 36, COM-02 = 95)."""
    rate_022(db, 'self')


def suggest_l1(client, h, gs_id: str, kpi: str, value):
    return client.post(f'/api/goal-sheets/{gs_id}/year-end/suggest', json={'side': 'L1', 'kpi_code': kpi, 'achievement': value}, headers=h)


def l1_rows(client, h, b: dict, typed: dict | None = None, picks: dict | None = None) -> list[dict]:
    """Every KPI of the L1 side: the number in the Manager box (or `typed`, or the target), the suggested level (or `picks`)."""
    typed, picks, out = typed or {}, picks or {}, []
    for code, p in kpis(b).items():
        mine = p['l1'] or {}
        value = typed.get(code, mine.get('achievement') if mine.get('achievement') is not None else p['target'])
        r = suggest_l1(client, h, b['goal_sheet_id'], code, value)
        assert r.status_code == 200, r.text
        level, note = picks.get(code, (r.json()['suggested'], None))
        out.append({'kpi_code': code, 'achievement': value, 'level': level, 'note': note})
    return out


def sample_l1_rows() -> list[dict]:
    """The L1 side of Sample_Calculation (Achievement (Manager), level, the nhận xét of COM-02)."""
    return [{'kpi_code': k, 'achievement': float(v['l1_ach']), 'level': v['l1'], 'note': v['note'] or 'Theo minh chứng cả năm.'}
            for k, v in sample_022().items()]


def put_l1(client, h, gs_id: str, rows: list[dict], revision: int | None, submit: bool = False):
    url = f'/api/goal-sheets/{gs_id}/year-end/l1' + ('/submit' if submit else '')
    body = {'revision': revision, 'lines': rows}
    return client.post(url, json=body, headers=h) if submit else client.put(url, json=body, headers=h)


def rate_l1(client, h, gs_id: str = GS_022, rows: list[dict] | None = None) -> dict:
    """Fill the five nhận xét tổng kết of the L1 (BR-47.5), then Submit the L1 rating; returns the block after."""
    fill_summary(client, h, gs_id, 'L1')
    b = block(client, h, gs_id)
    r = put_l1(client, h, gs_id, rows if rows is not None else l1_rows(client, h, b), b['revision'], submit=True)
    assert r.status_code == 200, r.text
    return r.json()


def talk(client, h, gs_id: str, text: str, kpi: str | None = None):
    return client.post(f'/api/goal-sheets/{gs_id}/year-end/talk', json={'kpi_code': kpi, 'content': text}, headers=h)


def upload_l1(client, h, gs_id: str, name: str = 'du_gio.pdf', kpi: str | None = 'ACA-01', data: bytes = b'%PDF-1.4 du gio'):
    return client.post(f'/api/goal-sheets/{gs_id}/year-end/attachments', headers=h, json={
        'kpi_code': kpi, 'side': 'L1', 'file_name': name, 'content_base64': base64.b64encode(data).decode()})


def hrms(client, h, set_id: str):
    r = client.post(f'/api/demo/hrms/changesets/{set_id}', headers=h)
    assert r.status_code == 200, r.text


def user(db, emp_code: str) -> str:
    return username(db, emp_code)


__all__ = ['steps']
