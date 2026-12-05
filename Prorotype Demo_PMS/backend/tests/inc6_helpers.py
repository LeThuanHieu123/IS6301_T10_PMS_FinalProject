"""Shared helpers of the INC-6 tests (Mid-Year, brief INC-06): TS accounts, the Mid-Year state of 2026, API calls."""
import base64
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


BOXES = {'achievements': 'Thành tích mẫu', 'strengths': 'Điểm mạnh mẫu', 'challenges': 'Khó khăn mẫu',
         'improvements': 'Cần cải thiện mẫu', 'action_plan': 'Kế hoạch mẫu'}


def fill_summary(client, h, gs_id: str, side: str, boxes: dict | None = None) -> dict:
    """CR-028, decision 0031 B2: the five Tổng kết boxes of one side are required for its Submit. Boxes already written
    keep their text; the empty ones get the sample text (or `boxes`). Returns the block after."""
    b = block(client, h, gs_id)
    had = b['summary']['self' if side == 'Employee' else 'l1'] or {}
    text = {k: had.get(k) or v for k, v in {**BOXES, **(boxes or {})}.items()}
    path = 'self' if side == 'Employee' else 'l1'
    r = client.put(f'/api/goal-sheets/{gs_id}/mid-year/{path}/summary', json={'revision': b['revision'], **text}, headers=h)
    assert r.status_code == 200, r.text
    return r.json()


def assert_no_empty_box_after_submit(db) -> None:
    """CR-028, decision 0031 B2: in the sample data every side that submitted its Mid-Year has its five Tổng kết boxes."""
    from sqlalchemy import select

    from app.data.feedback_tables import ReviewSummary
    from app.data.goal_tables import GoalSheet
    rows = {(r.goal_sheet_id, r.side): r for r in db.scalars(select(ReviewSummary).where(ReviewSummary.phase == 'MY'))}
    sides = 0
    for gs in db.scalars(select(GoalSheet)):
        for side, done in (('Employee', gs.my_self_submitted_at), ('L1', gs.my_l1_submitted_at)):
            if done:
                sides += 1
                r = rows.get((gs.goal_sheet_id, side))
                empty = [k for k in BOXES if not (r and (getattr(r, k) or '').strip())]
                assert not empty, f'{gs.goal_sheet_id} {side}: {empty}'
    assert sides > 0


def rate(client, h, gs_id: str, side: str, typed: dict | None = None, picks: dict | None = None) -> dict:
    """Fill every KPI of one side with the suggestion, fill the five Tổng kết boxes and Submit; returns the block after."""
    fill_summary(client, h, gs_id, side)
    b = block(client, h, gs_id)
    r = put_side(client, h, gs_id, side, rows_from(client, h, b, side, typed, picks), b['revision'], submit=True)
    assert r.status_code == 200, r.text
    return r.json()


def post_comment(client, h, gs_id: str, text: str, kpi: str | None = None, parent_id: int | None = None, files=()):
    """CR-026, BR-16.7: a comment or a reply is a multipart form (text, kpi_code?, parent_id?, files); `files` is a
    list of (file name, bytes). Every field goes as a part of the form, as the page sends it."""
    parts = [('text', (None, text))]
    if kpi:
        parts.append(('kpi_code', (None, kpi)))
    if parent_id is not None:
        parts.append(('parent_id', (None, str(parent_id))))
    parts += [('files', (name, body, 'application/octet-stream')) for name, body in files]
    return client.post(f'/api/goal-sheets/{gs_id}/comments', files=parts, headers=h)


def comment(client, h, gs_id: str, text: str, kpi: str | None = None, files=()):
    return post_comment(client, h, gs_id, text, kpi, None, files)


def reply(client, h, gs_id: str, parent_id: int, text: str, kpi: str | None = None, files=()):
    """CR-025, BR-16.5: a reply; the KPI of the comment it answers is used whatever `kpi` says."""
    return post_comment(client, h, gs_id, text, kpi, parent_id, files)


def download_file(client, h, attachment_id: int):
    """CR-026, BR-16.7: a file of a comment (not a file of a KPI, which is /api/attachments/<id>)."""
    return client.get(f'/api/comment-attachments/{attachment_id}', headers=h)


def react(client, h, comment_id: int, reaction: str | None):
    """CR-025, BR-16.6: put (or, with None, take back) the reaction of the caller on a comment or a reply."""
    return client.put(f'/api/comments/{comment_id}/reaction', json={'reaction': reaction}, headers=h)


def walk(c: dict):
    """A comment and, depth first, every reply under it (BR-16.5, up to three tiers)."""
    yield c
    for x in c['replies']:
        yield from walk(x)


def find_comment(b: dict, comment_id: int) -> dict:
    """A comment or a reply (any tier) by id anywhere in the block."""
    roots = [*b['comments'], *[c for p in kpis(b).values() for c in p['comments']]]
    for c in roots:
        for x in walk(c):
            if x['id'] == comment_id:
                return x
    raise AssertionError(f'comment {comment_id} not in the block')


def save_summary(client, h, gs_id: str, side: str, revision: int | None, **boxes):
    """CR-025, BR-47: the five boxes of the Tổng kết tab of one side (boxes left out are saved empty)."""
    path = 'self' if side == 'Employee' else 'l1'
    return client.put(f'/api/goal-sheets/{gs_id}/mid-year/{path}/summary', json={'revision': revision, **boxes}, headers=h)


def upload(client, h, gs_id: str, side: str, name: str = 'tong_ket.pdf', kpi: str | None = None, data: bytes = b'%PDF-1.4 tong ket'):
    """A file on a KPI, or (kpi None) on the Tổng kết tab (BR-47.2)."""
    return client.post(f'/api/goal-sheets/{gs_id}/attachments', headers=h, json={
        'kpi_code': kpi, 'side': side, 'file_name': name, 'content_base64': base64.b64encode(data).decode()})

