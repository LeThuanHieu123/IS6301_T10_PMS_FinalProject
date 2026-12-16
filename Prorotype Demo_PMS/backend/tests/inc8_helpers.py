"""Shared helpers of the INC-8 tests (brief INC-08 "INC-8"): the states of S-YELATE2026 on 12/12 and 16/12, the API of
menu 4 (pools, board, preview, level of the pool / a person, publish), the Year-End block of a goal sheet."""
import datetime as dt

from inc5_helpers import CAHR_C01, CAHR_C01_B, CHR_004, CHR_007, CHR_011, EMP_022, L1_020, go, sheet, told, username  # noqa: F401
from inc7a_helpers import GS_022, login  # noqa: F401

from app.scenarios.inc7b_yearend import ye_late_2026

REASON = 'Campus đánh giá cao hơn bell curve chuẩn'


def late(db, day: dt.date = dt.date(2026, 12, 16)) -> None:
    """S-YELATE2026: every L1 submitted except C04 EMP-059 (YE Manager-Missing from 16/12); the clock at `day` (≥ 10/12)."""
    ye_late_2026(db)
    go(db, day)


def pools(client, h) -> dict[str, dict]:
    r = client.get('/api/pools', params={'year': 2026}, headers=h)
    assert r.status_code == 200, r.text
    return {p['org_code']: p for p in r.json()}


def cid(client, h, org: str) -> int:
    return pools(client, h)[org]['cycle_id']


def board(client, h, org: str) -> dict:
    r = client.get(f'/api/pools/{cid(client, h, org)}/board', headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def member(b: dict, emp: str) -> dict:
    return next(m for m in b['members'] if m['emp_code'] == emp)


def apply_pool(client, h, org: str, level: str, reason: str | None = REASON):
    return client.post(f'/api/pools/{cid(client, h, org)}/level', json={'level_code': level, 'reason': reason}, headers=h)


def apply_person(client, h, gs_id: str, level: str, reason: str | None = 'Giữ điểm theo minh chứng riêng'):
    return client.post(f'/api/goal-sheets/{gs_id}/norm-level', json={'level_code': level, 'reason': reason}, headers=h)


def publish(client, h, org: str, reason: str | None = None, revision: int | None = None):
    """POST publish; `reason` = the reason of No Change for people still without a level (CR-033)."""
    body = {k: v for k, v in (('reason', reason), ('revision', revision)) if v is not None}
    return client.post(f'/api/pools/{cid(client, h, org)}/publish', json=body or None, headers=h)


def ok(r) -> dict:
    assert r.status_code == 200, r.text
    return r.json()


def year_end(client, h, gs_id: str = GS_022) -> dict:
    return ok(client.get(f'/api/goal-sheets/{gs_id}/year-end', headers=h))


def user(db, emp: str) -> str:
    return username(db, emp)
