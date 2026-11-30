"""INC-7b who sees what of the L1 side, the talk L1 ↔ HR and the files of the L1 (brief INC-07 "INC-7b" AC-b5 - AC-b7;
TS-28.1, TS-34.2, TS-37.2; BR-36, BR-37, BR-46; VIS-3 - VIS-6)."""
import datetime as dt
from decimal import Decimal

import pytest
from inc7b_helpers import (
    CAHR_C01,
    CAHR_C01_075,
    CAHR_C01_B,
    CHR_004,
    EMP_022,
    GS_022,
    L1_020,
    block,
    kpis,
    l1_rows,
    login,
    put_l1,
    rate_l1,
    sample_l1_rows,
    self_022,
    sheet,
    steps,
    talk,
    upload_l1,
    user,
    year_end_2026,
)

from app.scenarios import yearend_l1_steps


@pytest.mark.req('VIS-3', 'VIS-4', 'VIS-5', 'PM-31')
@pytest.mark.br('BR-36.2', 'BR-36.4')
def test_a_draft_is_seen_by_the_person_rating_only_then_hr_sees_it_once_submitted(client, db):
    year_end_2026(db, dt.date(2026, 10, 30))
    self_022(db)
    l1 = login(client, L1_020)
    b = block(client, l1)
    rows = l1_rows(client, l1, b, picks={'ACA-01': ('2A', 'Dự giờ tốt nhưng chưa đều')})
    assert put_l1(client, l1, GS_022, rows, b['revision']).status_code == 200
    for who in (CAHR_C01, CHR_004):
        hr = block(client, login(client, who))
        assert hr['l1_side']['visible'] is False and all(p['l1'] is None for p in kpis(hr).values()) and hr['score'] is None
    assert kpis(block(client, l1))['ACA-01']['l1']['note'] == 'Dự giờ tốt nhưng chưa đều'
    rate_l1(client, l1, rows=sample_l1_rows())
    for who in (CAHR_C01, CHR_004, L1_020):
        seen = block(client, login(client, who))
        assert seen['l1_side']['visible'] and seen['l1_side']['submitted_by'] == 'Lâm Thị Thu' and seen['score']['total'] == 7.758
        assert kpis(seen)['COM-02']['l1']['note'].startswith('L1 đổi từ 4A lên 3B')


@pytest.mark.ts('TS-28.1')
@pytest.mark.br('BR-37.1', 'BR-37.2', 'BR-37.3')
@pytest.mark.req('PM-22', 'VIS-6')
def test_ts28_1_l1_and_campus_hr_talk_the_employee_never_sees_it(client, db):
    year_end_2026(db, dt.date(2026, 10, 30))
    self_022(db)
    l1, hr = login(client, L1_020), login(client, CAHR_C01)
    out = rate_l1(client, l1, rows=sample_l1_rows())
    assert 'talk_hr' in out['allowed_actions']
    assert talk(client, hr, GS_022, 'Vì sao COM-02 lên 3B khi gợi ý 4A?', 'COM-02').status_code == 200
    r = talk(client, l1, GS_022, 'Hai khiếu nại trễ do lỗi email của trường, không do giáo viên.', 'COM-02')
    assert r.status_code == 200
    t = r.json()['talk']
    assert [(x['author'], x['role'], x['kpi_code']) for x in t] == [('Quách Thị Phương', 'Campus HR', 'COM-02'),
                                                                     ('Lâm Thị Thu', 'L1 Manager', 'COM-02')]
    assert block(client, hr)['talk'][1]['content'].startswith('Hai khiếu nại')
    assert put_l1(client, l1, GS_022, sample_l1_rows(), r.json()['revision']).status_code == 409   # talking never reopens it
    assert sheet(db, 'EMP-022').status == 'Pre-Normalized'
    me = login(client, EMP_022)
    mine = block(client, me)
    assert mine['talk'] is None and mine['comments'] == [] and all(p['l1'] is None for p in kpis(mine).values())
    assert talk(client, me, GS_022, 'Em muốn hỏi').status_code == 403
    assert talk(client, hr, GS_022, '').status_code == 409 and talk(client, hr, GS_022, 'x' * 1001).status_code == 409


@pytest.mark.ts('TS-37.2')
@pytest.mark.br('BR-36.9@INC-7')
@pytest.mark.req('DR-29@INC-7', 'DR-40@INC-7')
def test_ts37_2_only_corporate_hr_works_on_the_goal_sheet_of_a_campus_hr(client, db):
    year_end_2026(db, dt.date(2026, 10, 20))
    gs = sheet(db, 'EMP-075')
    assert gs.status == 'YE Self-Rated'
    yearend_l1_steps.rate_l1(db, gs)
    assert (sheet(db, 'EMP-075').pre_norm_score, sheet(db, 'EMP-075').pre_norm_level) == (Decimal('8.1'), '2A')
    other = login(client, CAHR_C01)                                                                     # EMP-027
    assert client.get('/api/goal-sheets/GS-2026-075/year-end', headers=other).status_code == 403
    assert talk(client, other, 'GS-2026-075', 'Hỏi về điểm').status_code == 403
    chr_ = login(client, CHR_004)
    b = block(client, chr_, 'GS-2026-075')
    assert (b['score']['total'], b['score']['level']) == (8.1, '2A')
    assert talk(client, chr_, 'GS-2026-075', 'Chị Tuyền đạt 8.10, đề nghị L1 bổ sung minh chứng ACA.').status_code == 200
    own = block(client, login(client, CAHR_C01_075), 'GS-2026-075')                                     # own: Employee only
    assert own['viewer'] == 'EMP' and own['talk'] is None and own['score'] is None
    assert talk(client, login(client, CAHR_C01_075), 'GS-2026-075', 'Tự hỏi về điểm của mình').status_code == 403   # DR-29
    third = login(client, CAHR_C01_B)                                                                   # EMP-074, C01
    assert talk(client, third, 'GS-2026-021', 'Hỏi L1 về EMP-021').status_code == 200                  # every Campus HR of C01


@pytest.mark.ts('TS-34.2')
@pytest.mark.br('BR-46.2@INC-7', 'BR-46.3@INC-7', 'BR-46.4@INC-7')
@pytest.mark.req('PM-43@INC-7', 'PM-44@INC-7')
def test_ts34_2_files_of_the_l1(client, db):
    year_end_2026(db, dt.date(2026, 10, 30))
    self_022(db)
    l1, hr, me = login(client, L1_020), login(client, CAHR_C01), login(client, EMP_022)
    assert upload_l1(client, l1, GS_022, 'virus.exe').status_code == 409
    assert upload_l1(client, l1, GS_022, data=b'x' * (5 * 1024 * 1024 + 1)).status_code == 409
    up = upload_l1(client, l1, GS_022)
    assert up.status_code == 200, up.text
    f = kpis(up.json())['ACA-01']['l1']['files'][0]
    assert f['can_remove'] and client.get(f'/api/attachments/{f["id"]}', headers=hr).status_code == 403   # before Submit
    extra = upload_l1(client, l1, GS_022, 'nham.pdf').json()
    gone = next(x for x in kpis(extra)['ACA-01']['l1']['files'] if x['name'] == 'nham.pdf')
    assert client.delete(f'/api/year-end/attachments/{gone["id"]}', headers=l1).status_code == 200          # removed before Submit
    for i in range(4):
        assert upload_l1(client, l1, GS_022, f'f{i}.png').status_code == 200
    assert upload_l1(client, l1, GS_022, 'f6.pdf').status_code == 409                                      # 6th file
    before = block(client, l1)
    rate_l1(client, l1, rows=sample_l1_rows())
    assert block(client, l1)['score']['total'] == 7.758                                                    # files never change the score
    assert upload_l1(client, l1, GS_022, 'late.pdf').status_code == 409
    assert client.delete(f'/api/year-end/attachments/{f["id"]}', headers=l1).status_code == 409
    assert client.get(f'/api/attachments/{f["id"]}', headers=hr).status_code == 200                        # Campus HR after Submit
    assert client.get(f'/api/attachments/{f["id"]}', headers=me).status_code == 403                        # employee: after publish
    assert before['revision'] < block(client, hr)['revision']


def test_the_menu_5_list_follows_the_year_end_steps(client, db):
    year_end_2026(db, dt.date(2026, 10, 30))
    self_022(db)
    l1 = login(client, L1_020)
    rate_l1(client, l1, rows=sample_l1_rows())
    t = client.get('/api/team-review', headers=l1).json()
    assert t['round'] == 'YE'
    cards = {r['emp_code']: r['card'] for r in t['rows']}
    assert cards['EMP-022'] == 'done' and cards['EMP-021'] == 'waiting_me'
    assert next(r for r in t['rows'] if r['emp_code'] == 'EMP-022')['l1_submitted_at'] is not None
    steps.rate_l1(db, sheet(db, 'EMP-021'))
    assert user(db, 'EMP-020') == L1_020
