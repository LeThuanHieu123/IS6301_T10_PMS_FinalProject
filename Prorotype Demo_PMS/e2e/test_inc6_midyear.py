"""INC-6 E2E (plan section 8, rule 5): main path of TS-36.1 / TS-36.2, TS-09.1, TS-31.1 and TS-35.2 on menus 5, 6 and the
tab Mid-Year of menu 3, with the accounts of brief INC-06. Other branches are API tests in backend/tests/test_inc6_*.py.
Starting states come from the scenarios S-MY2026 / S-REQ2026 / S-TS31 and calls of the API; the KPIs the test does not
type are saved as a draft through the API first (same endpoint as the button Lưu nháp)."""
import json
import re
import urllib.request

import pytest
from conftest import API, api, token
from playwright.sync_api import Page, expect

CHR_004, CHR_007 = 'EMP-004', 'EMP-007'


def scenario(code: str) -> None:
    api(f'/api/demo/scenarios/{code}', {}, token(CHR_004))


def clock(day: str) -> None:
    api('/api/demo/clock', {'date': day}, token(CHR_004))


def call(method: str, path: str, tok: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Content-Type': 'application/json', 'Authorization': f'Bearer {tok}'})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def draft(gs: str, emp: str, side: str, skip: tuple[str, ...] = (), submit: bool = False) -> None:
    """Fill every KPI of one side but `skip` with the suggested level of its number (or the target), through the API."""
    tok = token(emp)
    b = call('GET', f'/api/goal-sheets/{gs}/mid-year', tok)
    key = 'self' if side == 'Employee' else 'l1'
    lines = []
    for k in b['kras']:
        for p in k['kpis']:
            if p['kpi_code'] in skip:
                continue
            value = (p[key] or {}).get('achievement') or p['target']
            hint = call('POST', f'/api/goal-sheets/{gs}/mid-year/suggest', tok, {'side': side, 'kpi_code': p['kpi_code'], 'achievement': value})
            lines.append({'kpi_code': p['kpi_code'], 'achievement': value, 'level': hint['suggested']})
    path = f'/api/goal-sheets/{gs}/mid-year/{"self" if side == "Employee" else "l1"}' + ('/submit' if submit else '')
    call('POST' if submit else 'PUT', path, tok, {'revision': b['revision'], 'lines': lines})


def kpi(page: Page, code: str):
    return page.locator('li').filter(has=page.get_by_role('button', name=f'Xem rubric của {code}'))


def pick_level(page: Page, card, side: str, level: str) -> None:
    card.get_by_role('region', name=side).get_by_role('combobox', name='Mức').click()
    page.get_by_role('option', name=re.compile(f'^{level} ·')).click()


@pytest.mark.ts('TS-36.1', 'TS-36.2')
def test_ts36_employee_self_rates_then_l1_moves_com03(page: Page, login):
    scenario('S-MY2026')                                        # 01/07/2026: COM-03 of EMP-022 = 15 giờ from the LMS
    draft('GS-2026-022', 'EMP-022', 'Employee', skip=('ACA-01',))
    login('EMP-022', '/my-review')
    com03 = kpi(page, 'COM-03').get_by_role('region', name='Nhân viên tự đánh giá')
    expect(com03).to_contain_text('Tiến độ giữa năm 100% · Đạt mốc giữa năm · Cả năm: 15 / 30 giờ (50%) · Gợi ý: 3A')
    expect(kpi(page, 'COM-03').get_by_role('region', name='L1 chấm')).to_contain_text('Hiện sau khi công bố')
    aca = kpi(page, 'ACA-01')
    aca.get_by_role('region', name='Nhân viên tự đánh giá').get_by_label('Achievement (Emp.)').fill('80')
    expect(aca).to_contain_text('Progress 100% · Gợi ý: 3A')
    pick_level(page, aca, 'Nhân viên tự đánh giá', '3A')
    page.get_by_role('button', name='Submit tự đánh giá').click()
    page.get_by_role('dialog', name=re.compile('^Submit tự đánh giá')).get_by_role('button', name='Submit', exact=True).click()
    expect(page.locator('main').get_by_text('MY Self-Rated', exact=True).first).to_be_visible()
    login('EMP-020', '/team-review')
    page.get_by_role('link', name='Cao Minh Quân').click()
    l1 = kpi(page, 'COM-03').get_by_role('region', name='L1 chấm')
    l1.get_by_label('Achievement (Manager)').fill('12')
    expect(l1).to_contain_text('Tiến độ giữa năm 80% · Chưa đạt mốc giữa năm · Cả năm: 12 / 30 giờ (40%) · Gợi ý: 4B')


@pytest.mark.ts('TS-09.1')
def test_ts09_1_comments_between_l1_employee_and_campus_hr(page: Page, login):
    scenario('S-REQ2026')
    clock('2026-06-10')
    login('EMP-037', '/team-review/GS-2026-039')
    card = kpi(page, 'ACA-01')
    card.get_by_role('button', name=re.compile('^Comment của ACA-01')).click()
    card.get_by_label('Viết comment của aca-01').fill('Điểm dự giờ còn dưới chuẩn, em xem lại phần hoạt động nhóm.')
    card.get_by_role('button', name='Gửi').click()
    expect(card.get_by_role('list', name='Comment của ACA-01')).to_contain_text('Hoàng Gia Huy')
    page.get_by_label('Viết comment chung').fill('Nửa năm đầu em làm tốt phần giáo án.')
    page.get_by_role('button', name='Gửi').last.click()
    expect(page.get_by_role('list', name='Comment chung')).to_contain_text('L1 Manager')
    login('EMP-039', '/my-review')
    card = kpi(page, 'ACA-01')
    expect(card.get_by_role('list', name='Comment của ACA-01')).to_contain_text('Điểm dự giờ còn dưới chuẩn')
    card.get_by_label('Viết comment của aca-01').fill('Dạ em đã đăng ký dự giờ lại tháng 6.')
    card.get_by_role('button', name='Gửi').click()
    expect(card.get_by_role('list', name='Comment của ACA-01')).to_contain_text('Employee')
    login('EMP-041', '/goal-setting/GS-2026-039?tab=mid-year')
    page.get_by_label('Viết comment chung').fill('Tháng 7 có khóa bồi dưỡng dự giờ.')
    page.get_by_role('button', name='Gửi').last.click()
    expect(page.get_by_role('list', name='Comment chung')).to_contain_text('Campus HR')
    expect(page.get_by_role('button', name='Lưu nháp')).to_have_count(0)                   # menu 3: ratings read only
    draft('GS-2026-039', 'EMP-039', 'Employee', submit=True)
    draft('GS-2026-039', 'EMP-037', 'L1', submit=True)
    login('EMP-039', '/my-review')
    expect(page.locator('main').get_by_text('MY Manager-Rated', exact=True).first).to_be_visible()
    page.get_by_label('Viết comment chung').fill('Em cảm ơn thầy.')
    page.get_by_role('button', name='Gửi').last.click()
    expect(page.get_by_role('list', name='Comment chung')).to_contain_text('Em cảm ơn thầy.')
    told = call('GET', '/api/notifications', token('EMP-041'))
    assert any('vừa comment trên goal sheet Mid-Year' in n['body'] for n in (told['rows'] if isinstance(told, dict) else told))
    clock('2026-10-01')
    login('EMP-039', '/my-review')
    expect(page.get_by_role('status').first).to_contain_text('Comment đã khóa từ 01/10/2026')
    expect(page.get_by_role('button', name='Gửi')).to_have_count(0)


@pytest.mark.ts('TS-31.1')
def test_ts31_1_mid_year_closed_by_the_system(page: Page, login):
    scenario('S-TS31')                                          # 01/08/2026, the close job ran
    login('EMP-038', '/my-review')
    expect(page.get_by_text('Mid-Year chưa hoàn tất').first).to_be_visible()
    expect(page.get_by_role('status').first).to_contain_text('Mid-Year đã đóng ngày 31/07/2026 · Comment mở tới hết 30/09/2026')
    expect(page.get_by_role('button', name='Lưu nháp')).to_be_disabled()                  # rating locked, reason shown
    expect(page.get_by_text('Mid-Year đã đóng ngày 31/07/2026: rating Mid-Year đã khóa')).to_be_visible()
    login('EMP-037', '/team-review')
    expect(page.get_by_role('button', name=re.compile('Mid-Year chưa hoàn tất'))).to_contain_text('1')
    expect(page.get_by_role('row').filter(has_text='Vũ Thùy Dung')).to_contain_text('MY Completed')
    login('EMP-050', '/goal-setting/GS-2026-048')
    page.get_by_role('tab', name='Thông tin').click()
    expect(page.locator('main')).to_contain_text('Hệ thống nộp thay')


@pytest.mark.ts('TS-35.2')
def test_ts35_2_teacher_who_joined_in_june(page: Page, login):
    scenario('S-REQ2026')
    clock('2026-06-15')
    hr = token(CHR_007)
    api('/api/demo/hrms/changesets/teacher-a-c03', {}, hr)
    api('/api/accounts', {'emp_code': 'EMP-080', 'manual_roles': [], 'campuses': []}, hr)
    clock('2026-06-20')
    a = token('EMP-080')
    for k in call('GET', '/api/goal-sheets/GS-2026-080', a)['kras']:
        for p in k['kpis']:
            call('POST', '/api/goal-sheets/GS-2026-080/rubric-viewed', a, {'kpi_code': p['kpi_code']})
    call('POST', '/api/goal-sheets/GS-2026-080/submit', a, {'revision': call('GET', '/api/goal-sheets/GS-2026-080', a)['revision']})
    draft('GS-2026-080', 'EMP-080', 'Employee', submit=True)
    clock('2026-07-20')
    draft('GS-2026-080', 'EMP-046', 'L1', skip=('ACA-01',))
    login('EMP-046', '/team-review')
    page.get_by_role('link', name='Vũ Thảo Nguyên').click()
    pick_level(page, kpi(page, 'ACA-01'), 'L1 chấm', '3A')
    page.get_by_role('button', name='Submit rating Mid-Year').click()
    page.get_by_role('dialog', name=re.compile('^Submit rating Mid-Year')).get_by_role('button', name='Submit', exact=True).click()
    expect(page.locator('main').get_by_text('MY Manager-Rated', exact=True).first).to_be_visible()
