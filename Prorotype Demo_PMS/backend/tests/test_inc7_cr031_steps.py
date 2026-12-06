"""CR-031 (decision 0034 B0 - B3, B6): the Mid-Year and Year-End blocks send the steps of the review (`steps`) and the lines of
the deadline bar that are not deadlines (`notice_lines`, `notice_tone`), written once in services/rating. The screen only
draws them: Year-End has 4 steps (Tự đánh giá → L1 đánh giá → Chuẩn hóa → Công bố), Mid-Year 3 (… → Hoàn tất); a missing
side is a step "missed" with a warning; the flag "Mid-Year chưa hoàn tất" sits in the line of the step "Hoàn tất"; the
lines "đã khóa" go into the deadline bar. No rule changes: the states come from the status, the flags and the dates."""
import datetime as dt

import pytest
from inc6_helpers import block as my_block
from inc6_helpers import open_mid_year
from inc7a_helpers import CAHR_C01, CHR_004, EMP_022, L1_020, block, go, login, open_year_end
from inc8_helpers import late

from app.scenarios.inc7a_yearend import ye_due_2026

GS_2025 = 'GS-2025-022'
WAITING_WORDS = 'chờ chuẩn hóa'


def states(b: dict) -> list[str]:
    return [s['state'] for s in b['steps']]


def step(b: dict, key: str) -> dict:
    return next(s for s in b['steps'] if s['key'] == key)


def test_a_published_goal_sheet_has_four_steps_done(client, db):
    """GS-2025-022 published 12/12/2025: every step done, the last one says when and links to the result; no line anywhere
    still says the goal sheet waits for normalization (the bug of decision 0034 A1)."""
    for who in (EMP_022, CHR_004):
        h = login(client, who)
        r = client.get(f'/api/goal-sheets/{GS_2025}/year-end', headers=h)
        assert r.status_code == 200, r.text
        b = r.json()
        assert [s['key'] for s in b['steps']] == ['self', 'l1', 'norm', 'publish']
        assert [s['title'] for s in b['steps']] == ['Tự đánh giá', 'L1 đánh giá', 'Chuẩn hóa', 'Công bố']
        assert states(b) == ['done'] * 4
        last = step(b, 'publish')
        assert (last['note'], last['link'], last['chip'], last['warn']) == ('Đã công bố 12/12/2025', 'results', None, False)
        assert step(b, 'norm')['note'] == 'Đã chuẩn hóa'
        assert step(b, 'self')['note'].startswith('Đã Submit ')
        assert WAITING_WORDS not in r.text
        assert b['notice_tone'] == 'info'
        assert [x['kind'] for x in b['notice_lines']] == ['lock', 'lock']
        assert b['notice_lines'][0]['text'] == 'Tự đánh giá Year-End đã đóng ngày 31/10/2025'
        assert b['notice_lines'][1]['text'].startswith('Đánh giá Year-End của L1 đã đóng sau ')


@pytest.mark.br('BR-44.3')
def test_b_normalization_step_waits_and_a_missing_l1_skips_the_last_two(client, db):
    """S-YELATE2026 (16/12/2026): GS-2026-022 is Pre-Normalized, so the step "Chuẩn hóa" waits now with who normalizes (PM-33:
    Corporate HR); the employee sees the L1 step done without its date (he sees nothing of the L1 before publish, BR-36.1).
    EMP-059 is YE Manager-Missing: the L1 step is missed with a warning, "Chuẩn hóa" and "Công bố" are skipped."""
    late(db)
    b = block(client, login(client, L1_020))
    assert states(b) == ['done', 'done', 'current', 'upcoming']
    assert (step(b, 'norm')['note'], step(b, 'norm')['chip']) == ('Corporate HR đang chuẩn hóa', 'Đang chờ')
    assert (step(b, 'publish')['note'], step(b, 'publish')['link']) == ('Sau chuẩn hóa', None)
    assert step(b, 'l1')['note'].startswith('Đã Submit ') and len(step(b, 'l1')['note']) > len('Đã Submit ')
    mine = block(client, login(client, EMP_022))
    assert states(mine) == ['done', 'done', 'current', 'upcoming']
    assert step(mine, 'l1')['note'] == 'Đã Submit'
    missing = block(client, login(client, CHR_004), 'GS-2026-059')
    assert missing['status'] == 'YE Manager-Missing'
    assert states(missing) == ['done', 'missed', 'skipped', 'skipped']
    l1 = step(missing, 'l1')
    assert (l1['warn'], l1['chip'], l1['note']) == (True, 'Thiếu L1 rating', 'Quá hạn tối đa 15/12/2026')
    assert {step(missing, k)['note'] for k in ('norm', 'publish')} == {'Không vào chuẩn hóa'}
    assert all(s['chip'] is None for s in missing['steps'] if s['state'] == 'skipped')


@pytest.mark.br('BR-34.2')
def test_c_a_missing_self_rating_is_a_missed_step_with_the_5b_line(client, db):
    """S-YEDUE2026 (07/11/2026, TS-18.1): EMP-022 extended to 06/11 then locked at 5B: step 1 missed with a warning, the L1
    step waits now; the bar says the self rating closed on his own due date."""
    ye_due_2026(db)
    go(db, dt.date(2026, 11, 7))
    for who in (CAHR_C01, EMP_022):
        b = block(client, login(client, who))
        assert states(b)[:2] == ['missed', 'current']
        s = step(b, 'self')
        assert (s['warn'], s['chip'], s['note']) == (True, 'Quá hạn', 'Quá hạn 06/11/2026 · tính 5B mọi KPI')
        assert {'text': 'Tự đánh giá Year-End đã đóng ngày 06/11/2026', 'kind': 'lock'} in b['notice_lines']


def test_e_f_mid_year_done_once_closed_with_the_flag_in_its_line(client, db):
    """Mid-Year 2026 seen on 05/11/2026: nobody rated, Mid-Year closed on 31/07 with the flag (BR-43.4): "Hoàn tất" is done
    "Đã đóng 31/07/2026 · chưa hoàn tất" with a warning, the two sides "Chưa Submit". Mid-Year 2025 was completed: all done."""
    open_year_end(db, dt.date(2026, 11, 5))
    b = my_block(client, login(client, EMP_022), 'GS-2026-022')
    assert [s['key'] for s in b['steps']] == ['self', 'l1', 'done']
    assert states(b) == ['missed', 'missed', 'done']
    assert {step(b, k)['chip'] for k in ('self', 'l1')} == {'Chưa Submit'}
    end = step(b, 'done')
    assert (end['note'], end['warn'], end['link']) == ('Đã đóng 31/07/2026 · chưa hoàn tất', True, None)
    old = my_block(client, login(client, EMP_022), GS_2025)
    assert states(old) == ['done'] * 3
    assert (step(old, 'done')['note'], step(old, 'done')['warn']) == ('Đã đóng 31/07/2025', False)


def test_g_mid_year_bar_has_the_lock_lines_and_goal_first_turns_it_amber(client, db):
    """Decision 0034 B3: on 05/11/2026 the tab Mid-Year bar ends with the two lines "đã khóa"; while the goals are not
    submitted (EMP-022 Assigned on 01/06/2026) the line to act is in the bar and the bar is a warning."""
    open_year_end(db, dt.date(2026, 11, 5))
    b = my_block(client, login(client, EMP_022), 'GS-2026-022')
    assert b['notice_lines'] == [
        {'text': 'Mid-Year đã đóng ngày 31/07/2026: đánh giá đã khóa', 'kind': 'lock'},
        {'text': 'Comment đã khóa từ 01/10/2026 (mở Year-End): chỉ xem', 'kind': 'lock'}]
    assert b['notice_tone'] == 'info'


def test_g_goal_first_is_an_action_line(client, db):
    open_mid_year(db)
    b = my_block(client, login(client, EMP_022), 'GS-2026-022')
    assert b['status'] == 'Assigned'
    assert [x['kind'] for x in b['notice_lines']] == ['action']
    assert b['notice_lines'][0]['text'].startswith('Nộp mục tiêu ở menu 3 trước khi tự đánh giá Mid-Year')
    assert b['notice_tone'] == 'warning'
    assert states(b) == ['current', 'upcoming', 'upcoming']
    assert step(b, 'self')['chip'] == 'Đang chờ'


def test_g_mid_year_open_comment_line_after_close(client, db):
    """Between the close (31/07) and the Year-End (01/10) the comment is still open: a line "open", not "lock"."""
    open_mid_year(db, dt.date(2026, 8, 15))
    b = my_block(client, login(client, EMP_022), 'GS-2026-022')
    assert b['notice_lines'] == [
        {'text': 'Mid-Year đã đóng ngày 31/07/2026: đánh giá đã khóa', 'kind': 'lock'},
        {'text': 'Comment mở tới hết 30/09/2026', 'kind': 'open'}]
