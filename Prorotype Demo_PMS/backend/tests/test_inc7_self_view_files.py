"""INC-7a who sees the Year-End self rating, its files and its Tổng kết (brief INC-07 "INC-7a" AC-a4, AC-a5, AC-a8): VIS-2,
PM-19@INC-7, TS-34.1, BR-46.1@INC-7, PM-42@INC-7, BR-47.1 (Year-End reuses the tab, box 5 = Kế hoạch năm tới)."""
import pytest
from inc7a_helpers import (
    CAHR_C01,
    CHR_004,
    EMP_022,
    GS_022,
    L1_020,
    block,
    kpis,
    login,
    open_year_end,
    put_self,
    rate_self,
    save_summary,
    upload,
)

MB = 1024 * 1024


@pytest.mark.req('VIS-2', 'PM-19@INC-7')
def test_others_see_the_self_rating_only_once_submitted(client, db):
    open_year_end(db)
    me = login(client, EMP_022)
    b = block(client, me)
    put_self(client, me, GS_022, [{'kpi_code': 'ACA-01', 'achievement': 80, 'level': '3A', 'note': None}], b['revision'])
    assert kpis(block(client, me))['ACA-01']['self']['achievement'] == 80        # the employee sees his draft
    for user in (L1_020, CAHR_C01, CHR_004):
        seen = block(client, login(client, user))
        assert seen['self_side']['visible'] is False and kpis(seen)['ACA-01']['self'] is None
        assert seen['allowed_actions'] == ['talk_hr']                     # nothing on the rating; HR / L1 may talk (INC-7b)
    rate_self(client, me)
    for user in (L1_020, CAHR_C01, CHR_004):
        seen = block(client, login(client, user))
        assert seen['self_side']['visible'] is True and kpis(seen)['ACA-01']['self']['level'] == '3A'
        assert (kpis(seen)['ACA-01']['l1'] is None) == (user != L1_020)          # L1 draft: the person rating only (INC-7b)


@pytest.mark.ts('TS-34.1')
@pytest.mark.br('BR-46.1@INC-7')
@pytest.mark.req('PM-42@INC-7')
def test_ts34_1_files_of_the_employee_at_year_end(client, db):
    open_year_end(db)
    me = login(client, EMP_022)
    ok = upload(client, me, GS_022, 'du_gio.pdf', 'ACA-01', b'%PDF' + b'x' * MB)
    assert ok.status_code == 200, ok.text
    files = kpis(ok.json())['ACA-01']['self']['files']
    assert [(f['name'], f['can_remove']) for f in files] == [('du_gio.pdf', True)]
    big = upload(client, me, GS_022, 'lon.pdf', 'ACA-01', b'x' * (6 * MB))
    exe = upload(client, me, GS_022, 'chay.exe', 'ACA-01')
    assert (big.status_code, big.json()['code']) == (409, 'BR-46.3') and 'quá 5 MB' in big.json()['message']
    assert (exe.status_code, exe.json()['code']) == (409, 'BR-46.3')
    for i in range(4):
        assert upload(client, me, GS_022, f'them_{i}.pdf').status_code == 200
    sixth = upload(client, me, GS_022, 'thu_6.pdf')
    assert (sixth.status_code, sixth.json()['code']) == (409, 'BR-46.3')
    first = kpis(block(client, me))['ACA-01']['self']['files'][0]['id']
    gone = client.delete(f'/api/year-end/attachments/{first}', headers=me)
    assert gone.status_code == 200 and len(kpis(gone.json())['ACA-01']['self']['files']) == 4
    assert client.get(f'/api/attachments/{first + 1}', headers=login(client, L1_020)).status_code == 403   # draft: L1 not yet
    out = rate_self(client, me)                                                  # other KPIs without files: Submit is fine
    assert out['status'] == 'YE Self-Rated'
    assert all(not f['can_remove'] for f in kpis(out)['ACA-01']['self']['files'])
    assert upload(client, me, GS_022, 'sau_submit.pdf').status_code == 409
    fid = kpis(out)['ACA-01']['self']['files'][0]['id']
    assert client.delete(f'/api/year-end/attachments/{fid}', headers=me).status_code == 409
    assert client.get(f'/api/attachments/{fid}', headers=login(client, L1_020)).status_code == 200


def test_year_end_summary_of_the_employee(client, db):
    open_year_end(db)
    me = login(client, EMP_022)
    b = block(client, me)
    r = save_summary(client, me, GS_022, b['revision'], achievements='Dạy đủ 100% số tiết.', action_plan='Học thạc sĩ năm tới.')
    assert r.status_code == 200, r.text
    mine = r.json()['summary']['self']
    assert (mine['achievements'], mine['action_plan']) == ('Dạy đủ 100% số tiết.', 'Học thạc sĩ năm tới.')
    assert block(client, login(client, L1_020))['summary']['self'] is None
    out = rate_self(client, me)
    assert out['summary']['self']['achievements'] == 'Dạy đủ 100% số tiết.'
    assert block(client, login(client, L1_020))['summary']['self']['action_plan'] == 'Học thạc sĩ năm tới.'
    late = save_summary(client, me, GS_022, out['revision'], achievements='Sửa sau Submit')
    assert late.status_code == 409


def test_year_end_files_of_the_l1_side_are_refused_with_a_reason(client, db):
    """G4.7a F5, INC-7b: a file of the L1 side before the employee submitted is refused with the reason, not a crash."""
    open_year_end(db)
    l1 = login(client, L1_020)
    r = client.post(f'/api/goal-sheets/{GS_022}/year-end/attachments', headers=l1, json={
        'kpi_code': 'ACA-01', 'side': 'L1', 'file_name': 'l1.pdf', 'content_base64': 'JVBERg=='})
    assert r.status_code == 409 and 'Chờ nhân viên Submit' in r.json()['message']
