"""INC-8 who sees what before and after publish (brief INC-08 "INC-8" bảng "Ai thấy gì", AC-n7; BR-28.2, BR-36.3, BR-36.5,
BR-36.8, BR-36.9, BR-44.6, BR-46.4; VIS-7, VIS-8; PM-21, PM-31, PM-35, PM-44; TS-22.1, TS-28.2, TS-34.3)."""
import datetime as dt
from decimal import Decimal

import pytest
from inc7a_helpers import kpis
from inc8_helpers import (
    CAHR_C01,
    CHR_004,
    EMP_022,
    GS_022,
    L1_020,
    apply_person,
    apply_pool,
    late,
    login,
    ok,
    publish,
    user,
    year_end,
)

from app.data.feedback_tables import KpiAttachment

D = Decimal


@pytest.mark.br('BR-28.2', 'BR-36.3', 'BR-36.5', 'BR-36.8')
@pytest.mark.ts('TS-22.1')
@pytest.mark.req('VIS-7', 'VIS-8', 'PM-31@INC-8', 'PM-35', 'PM-30')
def test_ts22_1_before_publish_only_corporate_hr_sees_the_normalization(client, db):
    """C01 at −15% not published: Campus HR EMP-027 and L1 EMP-020 see 7.758 (2A), no 2B nor −15%; EMP-022 sees nothing of
    the L1; the L1 cannot change his submitted rating. After publish all three see 2B; EMP-022 gets the note, not 7.758 nor
    −15%."""
    late(db)
    h = login(client, CHR_004)
    ok(apply_pool(client, h, 'C01', 'NL-M15'))
    cahr, l1, me = login(client, CAHR_C01), login(client, L1_020), login(client, EMP_022)
    for who in (cahr, l1):
        b = year_end(client, who)
        assert (D(str(b['score']['total'])), b['score']['level'], b['final']) == (D('7.758'), '2A', None)
        assert '2B' not in str(b['final'])
    assert 'save_l1' not in year_end(client, l1)['allowed_actions']
    mine = year_end(client, me)
    assert mine['score'] is None and mine['final'] is None and all(k['l1'] is None for k in kpis(mine).values())
    ok(publish(client, h, 'C01'))
    for who in (cahr, l1):
        f = year_end(client, who)['final']
        assert (f['level'], D(str(f['pct'])), D(str(f['score']))) == ('2B', D('-0.15'), D('6.5943'))
    mine = year_end(client, me)
    f = mine['final']
    assert (f['level'], f['adjusted'], f['note'], f['pct'], f['score']) == ('2B', True, 'Đã điều chỉnh khi chuẩn hóa', None, None)
    assert (D(str(f['self_total'])), D(str(f['l1_total']))) == (D('8.08'), D('7.62'))
    assert mine['score'] is None and '7.758' not in str(mine)                    # never the score before (Q-04)


@pytest.mark.ts('TS-28.2')
@pytest.mark.req('PM-21@INC-8')
@pytest.mark.br('BR-37.4')
def test_ts28_2_employee_sees_the_l1_side_not_the_talk(client, db):
    late(db)
    h = login(client, CHR_004)
    talk = client.post(f'/api/goal-sheets/{GS_022}/year-end/talk', json={'content': 'Hỏi thêm về COM-02'}, headers=login(client, L1_020))
    assert talk.status_code == 200, talk.text
    ok(apply_pool(client, h, 'C01', 'NL-M15'))
    ok(publish(client, h, 'C01'))
    b = year_end(client, login(client, EMP_022))
    com = kpis(b)['COM-02']['l1']
    assert com is not None and com['note'] and com['achievement'] is not None and com['level']
    assert b['talk'] is None and b['l1_side']['visible'] is True and b['summary']['l1'] is not None
    assert year_end(client, login(client, L1_020))['talk'] is not None


@pytest.mark.ts('TS-34.3')
@pytest.mark.br('BR-46.4@INC-8')
@pytest.mark.req('PM-44@INC-8')
def test_ts34_3_employee_gets_the_files_of_the_l1_after_publish(client, db):
    late(db)
    f = KpiAttachment(goal_sheet_id=GS_022, kpi_code='COM-02', phase='YE', side='L1', file_name='minh_chung_l1.pdf',
                      file_type='pdf', file_size=4, uploaded_by='EMP-020',
                      uploaded_at=dt.datetime(2026, 11, 20, 9, 0, tzinfo=dt.UTC), content=b'%PDF')
    db.add(f)
    db.flush()
    me, h = login(client, EMP_022), login(client, CHR_004)
    assert kpis(year_end(client, me))['COM-02']['l1'] is None
    assert client.get(f'/api/attachments/{f.attachment_id}', headers=me).status_code in (403, 404)
    ok(apply_pool(client, h, 'C01', 'NL-M15'))
    ok(publish(client, h, 'C01'))
    files = kpis(year_end(client, me))['COM-02']['l1']['files']
    assert [x['name'] for x in files] == ['minh_chung_l1.pdf']
    assert client.get(f'/api/attachments/{f.attachment_id}', headers=me).status_code == 200


@pytest.mark.br('BR-44.6')
def test_l1_missing_reads_no_result_after_publish(client, db):
    late(db)
    h = login(client, CHR_004)
    ok(apply_pool(client, h, 'C04', 'NL-P15'))
    ok(publish(client, h, 'C04'))
    f = year_end(client, login(client, user(db, 'EMP-059')), 'GS-2026-059')['final']
    assert f['missing'] is True and f['message'] == 'Chưa có kết quả: thiếu L1 rating' and f['level'] is None


@pytest.mark.br('BR-36.9@INC-8')
def test_campus_hr_never_opens_a_campus_hr_goal_sheet_corporate_hr_does(client, db):
    """EMP-027 cannot open EMP-075's goal sheet (Campus HR of C01) before or after publish; Corporate HR sees 8.10 (2A) and
    then the final rating."""
    late(db)
    h, cahr = login(client, CHR_004), login(client, CAHR_C01)
    assert client.get('/api/goal-sheets/GS-2026-075/year-end', headers=cahr).status_code == 403
    assert year_end(client, h, 'GS-2026-075')['score']['level'] == '2A'
    ok(apply_pool(client, h, 'C01', 'NL-M15'))
    ok(publish(client, h, 'C01'))
    assert client.get('/api/goal-sheets/GS-2026-075/year-end', headers=cahr).status_code == 403
    assert year_end(client, h, 'GS-2026-075')['final']['level'] == '2B'            # 8.1 × 0.85 = 6.885 → 2B


@pytest.mark.br('BR-24.2')
@pytest.mark.req('PM-35')
def test_cr031_details_of_the_normalization_only_for_l1_and_hr(client, db):
    """CR-031 (decision 0034 C5): after publish the L1 and HR read, for "Xem chi tiết chuẩn hóa", the score before
    normalization, the level of the pool and the level of his own with its reason; the employee gets none of them."""
    late(db)
    h = login(client, CHR_004)
    ok(apply_pool(client, h, 'C01', 'NL-M15'))
    ok(apply_person(client, h, GS_022, 'NL-M05'))
    ok(publish(client, h, 'C01'))
    for who in (L1_020, CAHR_C01):
        f = year_end(client, login(client, who))['final']
        assert (D(str(f['pre_score'])), D(str(f['pool_pct'])), D(str(f['own_pct']))) == (D('7.758'), D('-0.15'), D('-0.05'))
        assert f['own_reason'] == 'Giữ điểm theo minh chứng riêng' and D(str(f['pct'])) == D('-0.05')
    other = year_end(client, login(client, CHR_004), 'GS-2026-021')['final']
    assert D(str(other['pool_pct'])) == D('-0.15') and other['own_pct'] is None and other['own_reason'] is None
    f = year_end(client, login(client, EMP_022))['final']
    assert (f['pre_score'], f['pool_pct'], f['own_pct'], f['own_reason']) == (None, None, None, None)
