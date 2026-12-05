"""INC-6 CR-025: tab Tổng kết (BR-47.1, BR-47.3, BR-47.4): TS-42.1, TS-42.2, BR-36.7, BR-46.4, PM-18, PM-28, PM-42, PM-43, VIS-9, VIS-10.
EMP-022 (C01, L1 EMP-020, Campus HR C01 EMP-027): the employee and the L1 each fill five boxes, the other people see them only
after that side submitted. Mid-Year has no score (BR-33.2)."""
import pytest
from inc6_helpers import (
    CAHR_C01,
    CHR_004,
    EMP_022,
    L1_020,
    block,
    kpis,
    login,
    open_mid_year,
    put_side,
    rate,
    rows_from,
    save_summary,
    submit_goals,
    upload,
)

GS = 'GS-2026-022'
BOXES = ('achievements', 'strengths', 'challenges', 'improvements', 'action_plan')


def _ready(client, db):
    open_mid_year(db)
    submit_goals(db, 'EMP-022')
    return login(client, EMP_022), login(client, L1_020), login(client, CAHR_C01)


def _keys(x):
    """Every key of a JSON value, however deep."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield k
            yield from _keys(v)
    elif isinstance(x, list):
        for v in x:
            yield from _keys(v)


def _filled(side: dict | None) -> dict[str, str]:
    return {k: v for k, v in (side or {}).items() if k in BOXES and v}


@pytest.mark.ts('TS-42.1')
@pytest.mark.br('BR-47.1', 'BR-47.2', 'BR-47.3', 'BR-46.4')
@pytest.mark.req('PM-18', 'PM-42', 'VIS-9')
def test_ts42_1_the_employee_fills_the_summary_and_submits(client, db):
    me, l1, hr = _ready(client, db)
    b = block(client, me, GS)
    assert _filled(b['summary']['self']) == {} and b['summary']['self']['files'] == [] and b['summary']['l1'] is None
    saved = save_summary(client, me, GS, 'Employee', b['revision'], achievements='Hoàn thành 12 / 12 buổi dự giờ.',
                         action_plan='Học thêm khóa phương pháp dạy tích cực.')
    assert saved.status_code == 200, saved.text
    mine = saved.json()['summary']['self']
    assert _filled(mine) == {'achievements': 'Hoàn thành 12 / 12 buổi dự giờ.', 'action_plan': 'Học thêm khóa phương pháp dạy tích cực.'}
    assert (mine['saved_by'], mine['on_behalf_of']) == ('Cao Minh Quân', None) and mine['saved_at']
    assert saved.json()['revision'] == b['revision'] + 1                           # DR-05: every save counts
    up = upload(client, me, GS, 'Employee', 'tong_ket_6_thang.pdf')                # no KPI: the file of the Tổng kết tab
    assert up.status_code == 200, up.text
    f = up.json()['summary']['self']['files'][0]
    assert (f['name'], f['type'], f['can_remove']) == ('tong_ket_6_thang.pdf', 'PDF', True)
    assert all(p['self']['files'] == [] for p in kpis(up.json()).values())         # not a file of a KPI
    for h in (l1, hr):                                                             # before Submit: only the employee
        assert block(client, h, GS)['summary']['self'] is None
        assert client.get(f'/api/attachments/{f["id"]}', headers=h).status_code == 403
    b = block(client, me, GS)                                                      # TS-42.1 bản 24: the first Submit stops, the 3 empty boxes named
    refused = put_side(client, me, GS, 'Employee', rows_from(client, me, b, 'Employee'), b['revision'], submit=True)
    assert (refused.status_code, refused.json()['code']) == (409, 'BR-47.1')
    assert sorted(refused.json()['fields']) == ['summary.challenges', 'summary.improvements', 'summary.strengths']
    out = rate(client, me, GS, 'Employee')                                         # fills the 3 left (rate() keeps the two written), Submits again
    assert out['status'] == 'MY Self-Rated'
    mine = out['summary']['self']
    assert len(_filled(mine)) == 5 and mine['achievements'] == 'Hoàn thành 12 / 12 buổi dự giờ.'
    for h in (l1, hr, login(client, CHR_004)):
        seen = block(client, h, GS)['summary']['self']
        assert _filled(seen) == _filled(mine) and [x['name'] for x in seen['files']] == ['tong_ket_6_thang.pdf']
        assert client.get(f'/api/attachments/{f["id"]}', headers=h).status_code == 200
    assert block(client, l1, GS)['summary']['self']['files'][0]['can_remove'] is False
    assert save_summary(client, me, GS, 'Employee', out['revision'], strengths='Sửa muộn').status_code == 409   # locked
    assert upload(client, me, GS, 'Employee', 'them.pdf').status_code == 409
    assert client.delete(f'/api/attachments/{f["id"]}', headers=me).status_code == 409
    assert _filled(block(client, me, GS)['summary']['self']) == _filled(mine)


@pytest.mark.ts('TS-42.2')
@pytest.mark.br('BR-47.1', 'BR-47.3', 'BR-47.4', 'BR-36.7', 'BR-33.2')
@pytest.mark.req('PM-28', 'PM-43', 'VIS-10')
def test_ts42_2_the_l1_summary_and_the_results_table(client, db):
    me, l1, hr = _ready(client, db)
    rate(client, me, GS, 'Employee')
    b = block(client, l1, GS)
    r = save_summary(client, l1, GS, 'L1', b['revision'], strengths='Giảng dạy chắc, được học viên đánh giá cao.',
                     improvements='Chủ động chia sẻ giáo án với tổ.')
    assert r.status_code == 200, r.text
    assert upload(client, l1, GS, 'L1', 'nhan_xet_l1.pdf').status_code == 200
    mine = block(client, l1, GS)['summary']['l1']
    assert (mine['saved_by'], mine['on_behalf_of']) == ('Lâm Thị Thu', None) and len(mine['files']) == 1
    for h in (me, hr):                                                             # before the L1 Submit: only the rater
        assert block(client, h, GS)['summary']['l1'] is None
    out = rate(client, l1, GS, 'L1')                                               # TS-42.2 bản 24: the L1 fills all 5 boxes, then Submits
    assert out['status'] == 'MY Manager-Rated'
    for h in (me, hr, login(client, CHR_004)):
        seen = block(client, h, GS)
        assert _filled(mine).items() <= _filled(seen['summary']['l1']).items() and seen['summary']['l1']['files'][0]['name'] == 'nhan_xet_l1.pdf'
        assert len(_filled(seen['summary']['l1'])) == len(_filled(seen['summary']['self'])) == 5   # CR-028: all five before Submit
        for k in seen['kras']:                                                     # BR-47.4: levels of both sides per KRA
            assert k['kra_weight'] > 0 and all(p['self']['level'] and p['l1']['level'] for p in k['kpis'])
        assert not [k for k in _keys(seen) if 'score' in k]                        # BR-33.2: no score at Mid-Year
    assert save_summary(client, l1, GS, 'L1', out['revision'], strengths='Sửa muộn').status_code == 409


@pytest.mark.br('BR-47.1', 'BR-47.3')
@pytest.mark.req('PM-18', 'PM-28')
def test_the_five_boxes_and_who_may_write_them(client, db):
    me, l1, hr = _ready(client, db)
    rev = block(client, me, GS)['revision']
    full = save_summary(client, me, GS, 'Employee', rev, **{k: 'x' * 1000 for k in BOXES})
    assert full.status_code == 200 and all(len(full.json()['summary']['self'][k]) == 1000 for k in BOXES)
    over = save_summary(client, me, GS, 'Employee', rev + 1, achievements='ok', strengths='x' * 1001)
    assert over.status_code == 409 and over.json()['fields']['strengths'].startswith('Tối đa 1.000')
    assert block(client, me, GS)['summary']['self']['achievements'] == 'x' * 1000          # nothing of the refused save stays
    cleared = save_summary(client, me, GS, 'Employee', rev + 1)                            # a draft may be empty; the Submit checks (CR-028)
    assert cleared.status_code == 200 and _filled(cleared.json()['summary']['self']) == {}
    assert save_summary(client, l1, GS, 'Employee', rev + 2, achievements='L1 viết hộ').status_code == 403   # PM-18: the employee
    assert save_summary(client, me, GS, 'L1', rev + 2, achievements='Tự viết phần L1').status_code == 403   # PM-28: the L1
    assert save_summary(client, hr, GS, 'L1', rev + 2, achievements='HR viết').status_code == 403
    assert save_summary(client, me, GS, 'Employee', rev + 2, achievements='Lần thứ ba').status_code == 200
    # the L1 box is closed until the employee submitted (BR-43.2), like the L1 rating
    early = save_summary(client, l1, GS, 'L1', rev + 3, strengths='Sớm quá')
    assert early.status_code == 409 and 'Chờ nhân viên Submit' in early.json()['message']
