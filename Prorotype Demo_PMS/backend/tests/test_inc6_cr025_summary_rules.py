"""INC-6 CR-025: tab Tổng kết, các trường hợp biên (BR-47.2, BR-47.3): file của phần Tổng kết, revision (DR-05), khóa theo
ngày (BR-43.3), người làm thay (BR-45.2), phần nháp còn nguyên sau khi đóng Mid-Year."""
import datetime as dt

import pytest
from inc6_helpers import (
    CHR_007,
    EMP_022,
    EMP_038,
    EMP_039,
    L1_020,
    L1_036,
    L1_037,
    block,
    go,
    kpis,
    login,
    open_mid_year,
    rate,
    save_summary,
    submit_goals,
    upload,
)

GS = 'GS-2026-022'


@pytest.mark.br('BR-47.2', 'BR-46.3')
@pytest.mark.req('PM-42', 'PM-43')
def test_summary_files_follow_br_46_3_apart_from_the_files_of_the_kpis(client, db):
    open_mid_year(db)
    submit_goals(db, 'EMP-022')
    me, l1 = login(client, EMP_022), login(client, L1_020)
    for i in range(5):
        r = upload(client, me, GS, 'Employee', f'tong_ket_{i}.pdf')
        assert r.status_code == 200, r.text
    sixth = upload(client, me, GS, 'Employee', 'them.pdf')
    assert sixth.status_code == 409 and sixth.json()['code'] == 'BR-46.3' and 'đã có 5 file' in sixth.json()['message']
    for bad in (upload(client, me, GS, 'Employee', 'virus.exe'), upload(client, me, GS, 'Employee', 'rong.pdf', data=b''),
                upload(client, me, GS, 'Employee', 'lon.pdf', data=b'x' * (5 * 1024 * 1024 + 1))):
        assert bad.status_code == 409 and bad.json()['code'] == 'BR-46.3'
    assert upload(client, me, GS, 'Employee', 'kpi.pdf', kpi='ACA-01').status_code == 200   # the five of a KPI count apart
    b = block(client, me, GS)
    assert len(b['summary']['self']['files']) == 5 and len(kpis(b)['ACA-01']['self']['files']) == 1
    gone = client.delete(f'/api/attachments/{b["summary"]["self"]["files"][0]["id"]}', headers=me)
    assert gone.status_code == 200 and len(gone.json()['summary']['self']['files']) == 4
    assert upload(client, me, GS, 'Employee', 'them.pdf').status_code == 200
    assert upload(client, l1, GS, 'Employee', 'cua_l1.pdf').status_code == 403            # PM-42: the employee only
    assert upload(client, me, GS, 'Employee', 'x.pdf', kpi='KHONG-CO').status_code == 409
    rate(client, me, GS, 'Employee')
    for i in range(5):                                                                    # the L1 has his own five
        assert upload(client, l1, GS, 'L1', f'l1_{i}.pdf').status_code == 200
    assert upload(client, l1, GS, 'L1', 'l1_6.pdf').status_code == 409
    assert len(block(client, l1, GS)['summary']['l1']['files']) == 5
    assert block(client, me, GS)['summary']['l1'] is None                                 # his files are hidden with his boxes


@pytest.mark.br('BR-47.3')
@pytest.mark.req('PM-18')
def test_an_old_page_cannot_save_the_summary_and_a_goal_not_submitted_cannot_write(client, db):
    open_mid_year(db)
    me = login(client, EMP_022)                                                           # EMP-022 is still Assigned
    b = block(client, me, GS)
    assert 'save_self' not in b['allowed_actions'] and b['summary']['self'] is not None
    shut = save_summary(client, me, GS, 'Employee', b['revision'], achievements='Chưa nộp mục tiêu')
    assert shut.status_code == 409 and 'Nộp mục tiêu' in shut.json()['message']
    submit_goals(db, 'EMP-022')
    b = block(client, me, GS)
    a = save_summary(client, me, GS, 'Employee', b['revision'], achievements='Bản của tab thứ nhất')
    assert a.status_code == 200
    old = save_summary(client, me, GS, 'Employee', b['revision'], achievements='Bản của tab thứ hai')   # the revision of before
    assert old.status_code == 409 and old.json()['code'] == 'DR-05'
    assert block(client, me, GS)['summary']['self']['achievements'] == 'Bản của tab thứ nhất'
    assert save_summary(client, me, GS, 'Employee', None, achievements='Không có revision').status_code == 409


@pytest.mark.br('BR-47.3', 'BR-43.3')
@pytest.mark.req('PM-18')
def test_the_summary_locks_after_the_close_date_and_the_draft_stays(client, db):
    open_mid_year(db, dt.date(2026, 7, 31))
    me, l1 = login(client, EMP_039), login(client, L1_037)
    gs = 'GS-2026-039'
    b = block(client, me, gs)
    assert save_summary(client, me, gs, 'Employee', b['revision'], challenges='Lịch dạy kín.').status_code == 200   # 31/07: last day
    assert upload(client, me, gs, 'Employee', 'tong_ket.pdf').status_code == 200
    go(db, dt.date(2026, 8, 1))                                                            # the system closes Mid-Year
    b = block(client, me, gs)
    assert b['status'] == 'MY Completed' and b['summary']['self']['challenges'] == 'Lịch dạy kín.'    # the draft is kept
    assert len(b['summary']['self']['files']) == 1 and b['summary']['self']['files'][0]['can_remove'] is False
    late = save_summary(client, me, gs, 'Employee', b['revision'], challenges='Sửa sau khi đóng')
    assert late.status_code == 409 and late.json()['code'] == 'BR-43.3'
    assert upload(client, me, gs, 'Employee', 'muon.pdf').status_code == 409
    assert block(client, l1, gs)['summary']['self'] is None                                # never submitted: still hidden


@pytest.mark.br('BR-47.3', 'BR-45.2')
@pytest.mark.req('PM-27', 'PM-28', 'PM-43')
def test_the_backup_saves_the_l1_summary_in_the_name_of_the_l1_who_left(client, db):
    open_mid_year(db, dt.date(2026, 6, 5))
    hr = login(client, CHR_007)
    emp = login(client, EMP_038)
    rate(client, emp, 'GS-2026-038', 'Employee')
    assert client.post('/api/demo/hrms/changesets/emp037-leaves', headers=hr).status_code == 200      # L1 EMP-037 leaves
    backup = login(client, L1_036)
    b = block(client, backup, 'GS-2026-038')
    r = save_summary(client, backup, 'GS-2026-038', 'L1', b['revision'], strengths='Thầy Toàn nhận xét thay thầy Huy.')
    assert r.status_code == 200, r.text
    mine = r.json()['summary']['l1']
    assert (mine['saved_by'], mine['on_behalf_of']) == ('Phạm Văn Toàn', 'Hoàng Gia Huy')
    assert upload(client, backup, 'GS-2026-038', 'L1', 'bien_ban.pdf').status_code == 200
    rate(client, backup, 'GS-2026-038', 'L1')
    seen = block(client, emp, 'GS-2026-038')['summary']['l1']
    assert (seen['strengths'], seen['on_behalf_of']) == ('Thầy Toàn nhận xét thay thầy Huy.', 'Hoàng Gia Huy')
    assert seen['files'][0]['name'] == 'bien_ban.pdf'
