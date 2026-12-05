"""INC-6 CR-025 / CR-026: the demo scenario S-MY2026 / S-MYCLOSE2026 carries the new examples (replies down to the 3rd tier and
a comment with a picture in the C02 talk, TS-09.2 / TS-09.4; the reactions, TS-09.3; the Tổng kết boxes of EMP-039 and EMP-022
with their L1, TS-42.1 / TS-42.2), written through the services as the right people."""
from inc6_helpers import CAHR_C01, EMP_022, EMP_039, L1_020, assert_no_empty_box_after_submit, block, find_comment, kpis, login

from app.scenarios.inc6_midyear import close_2026


def test_the_scenario_has_replies_reactions_and_summaries(client, db):
    close_2026(db)
    emp, l1 = login(client, EMP_039), login(client, L1_020)
    b = block(client, emp, 'GS-2026-039')
    root, mine, pic = kpis(b)['ACA-01']['comments']                                # EMP-037's comment, EMP-039's own, EMP-039's picture
    first = root['replies']
    assert [(x['emp_code'], x['kpi_code'], x['depth']) for x in first] == [('EMP-039', 'ACA-01', 1)]                        # TS-09.2
    tier2 = first[0]['replies']
    assert [(x['emp_code'], x['depth']) for x in tier2] == [('EMP-037', 2)]                                                 # CR-026: tier 2
    tier3 = tier2[0]['replies']                                                    # tier 3: the answer, then the answer to it (still tier 3)
    assert [(x['emp_code'], x['depth'], x['reply_to_name']) for x in tier3] == [('EMP-039', 3, None), ('EMP-037', 3, 'Phan Trọng Nghĩa')]
    assert [(f['file_name'], f['is_image']) for f in pic['attachments']] == [('lich_du_gio.png', True)]                     # TS-09.4
    assert b['counts']['comments'] == 10 and kpis(b)['ACA-01']['comment_count'] == 7
    got = find_comment(b, mine['id'])['reactions']                                 # TS-09.3
    assert got['counts'] == {'like': 0, 'love': 1, 'clap': 1, 'wow': 0, 'sad': 0} and got['mine'] == 'love'
    assert sorted(p['reaction'] for p in got['people']) == ['clap', 'love']        # the Campus HR changed Thích into Hoan hô
    assert b['summary']['self']['achievements'].startswith('Hoàn thành 10 / 12') and b['summary']['l1']['strengths'].startswith('Giáo án chắc')
    gs22 = block(client, login(client, EMP_022), 'GS-2026-022')                    # TS-42.1, TS-42.2 (EMP-022 self 06/07, EMP-020 10/07)
    assert gs22['summary']['self']['action_plan'].startswith('Học thêm khóa')
    for side in ('self', 'l1'):                                                     # CR-028: no box of a submitted side is empty
        assert all(gs22['summary'][side][k].strip() for k in ('achievements', 'strengths', 'challenges', 'improvements', 'action_plan'))
    assert (gs22['summary']['l1']['strengths'], gs22['summary']['l1']['saved_by']) == ('Giảng dạy chắc, được học viên đánh giá cao.', 'Lâm Thị Thu')
    seen = block(client, login(client, CAHR_C01), 'GS-2026-022')['summary']
    assert seen['self'] is not None and seen['l1'] is not None                     # both sides were submitted
    assert block(client, l1, 'GS-2026-022')['summary']['l1']['improvements'] == 'Chủ động chia sẻ giáo án với tổ.'
    assert_no_empty_box_after_submit(db)                                           # CR-028: every submitted side, 2025 and 2026
