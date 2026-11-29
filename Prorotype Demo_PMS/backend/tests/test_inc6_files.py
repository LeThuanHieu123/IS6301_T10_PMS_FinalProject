"""INC-6 files on a KPI at Mid-Year (brief INC-06 AC-5): BR-46.1 - BR-46.4, PM-42, PM-43, PM-44."""
import base64

import pytest
from inc6_helpers import CAHR_C01, CHR_004, EMP_022, L1_020, block, kpis, login, open_mid_year, rate, submit_goals

GS = 'GS-2026-022'
PDF = base64.b64encode(b'%PDF-1.4 ke hoach bai giang').decode()


def _up(client, h, side: str, name: str = 'ke_hoach_bai_giang.pdf', data: str = PDF, kpi: str = 'ACA-01'):
    return client.post(f'/api/goal-sheets/{GS}/attachments',
                       json={'kpi_code': kpi, 'side': side, 'file_name': name, 'content_base64': data}, headers=h)


@pytest.mark.br('BR-46.1', 'BR-46.3', 'BR-46.4')
@pytest.mark.req('PM-42', 'PM-44')
def test_employee_files(client, db):
    open_mid_year(db)
    submit_goals(db, 'EMP-022')
    me, l1, hr, chr_ = login(client, EMP_022), login(client, L1_020), login(client, CAHR_C01), login(client, CHR_004)
    r = _up(client, me, 'Employee')
    assert r.status_code == 200, r.text
    f = kpis(r.json())['ACA-01']['self']['files'][0]
    assert (f['name'], f['type'], f['by'], f['can_remove']) == ('ke_hoach_bai_giang.pdf', 'PDF', 'Cao Minh Quân', True)
    assert client.get(f'/api/attachments/{f["id"]}', headers=me).content.startswith(b'%PDF')
    for h in (l1, hr, chr_):                                       # draft: only the employee (BR-46.4)
        assert client.get(f'/api/attachments/{f["id"]}', headers=h).status_code == 403
    bad = _up(client, me, 'Employee', name='virus.exe')
    assert bad.status_code == 409 and bad.json()['code'] == 'BR-46.3'
    big = _up(client, me, 'Employee', data=base64.b64encode(b'x' * (5 * 1024 * 1024 + 1)).decode())
    assert big.status_code == 409 and 'quá 5 MB' in big.json()['message']
    for i in range(4):
        assert _up(client, me, 'Employee', name=f'anh_{i}.png').status_code == 200
    sixth = _up(client, me, 'Employee', name='them.docx')
    assert sixth.status_code == 409 and 'đã có 5 file' in sixth.json()['message']
    assert _up(client, me, 'Employee', name='them.docx', kpi='ACA-02').status_code == 200     # per KPI
    assert _up(client, l1, 'Employee').status_code == 403                                     # PM-42: the employee only
    rate(client, me, GS, 'Employee')
    for h in (l1, hr, chr_):
        assert client.get(f'/api/attachments/{f["id"]}', headers=h).status_code == 200
    locked = client.delete(f'/api/attachments/{f["id"]}', headers=me)
    assert locked.status_code == 409                                                          # Submit locks (BR-46.1)
    assert _up(client, me, 'Employee', kpi='COM-01').status_code == 409


@pytest.mark.br('BR-46.2', 'BR-46.4')
@pytest.mark.req('PM-43', 'PM-44')
def test_l1_files(client, db):
    open_mid_year(db)
    submit_goals(db, 'EMP-022')
    me, l1, hr = login(client, EMP_022), login(client, L1_020), login(client, CAHR_C01)
    assert _up(client, l1, 'L1').status_code == 409                    # before the self rating there is no L1 rating
    rate(client, me, GS, 'Employee')
    r = _up(client, l1, 'L1', name='bien_ban_du_gio.xlsx')
    assert r.status_code == 200, r.text
    f = kpis(r.json())['ACA-01']['l1']['files'][0]
    assert f['type'] == 'Excel'
    assert client.get(f'/api/attachments/{f["id"]}', headers=me).status_code == 403            # employee: once the L1 submits
    assert client.get(f'/api/attachments/{f["id"]}', headers=hr).status_code == 403
    assert kpis(block(client, me, GS))['ACA-01']['l1'] is None
    removed = client.delete(f'/api/attachments/{f["id"]}', headers=l1)
    assert removed.status_code == 200 and kpis(removed.json())['ACA-01']['l1']['files'] == []
    keep = kpis(_up(client, l1, 'L1', name='bien_ban.pdf').json())['ACA-01']['l1']['files'][0]
    rate(client, l1, GS, 'L1')
    assert client.get(f'/api/attachments/{keep["id"]}', headers=me).status_code == 200
    assert client.get(f'/api/attachments/{keep["id"]}', headers=hr).status_code == 200
    assert client.delete(f'/api/attachments/{keep["id"]}', headers=l1).status_code == 409
