"""INC-6 E2E (plan section 8, rule 5): main path of TS-36.1 / TS-36.2, TS-09.1, TS-31.1 and TS-35.2 on menus 5, 6 and the
tab Mid-Year of menu 3, with the accounts of brief INC-06. Other branches are API tests in backend/tests/test_inc6_*.py.
Starting states come from the scenarios S-MY2026 / S-REQ2026 / S-TS31 and calls of the API; the KPIs the test does not
type are saved as a draft through the API first (same endpoint as the button Lưu of the drawer). CR-025: the rating is
done in the drawer of each KPI (open it with a double-click on the row), the status shows "Self Rated" / "Manager Rated".
The new CR-025 paths (Sau / Trước, Tổng kết, replies, reactions, double-click) are in test_inc6_cr025.py."""
import json
import re
import urllib.request

import pytest
from conftest import API, api, token
from playwright.sync_api import Locator, Page, expect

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


BOXES = {'achievements': 'Thành tích mẫu', 'strengths': 'Điểm mạnh mẫu', 'challenges': 'Khó khăn mẫu',
         'improvements': 'Cần cải thiện mẫu', 'action_plan': 'Kế hoạch mẫu'}


def fill_summary(gs: str, emp: str, side: str) -> None:
    """CR-028 (decision 0031 B2): the five Tổng kết boxes of a side are required for its Submit; fill the empty ones through
    the API (a box already written keeps its text)."""
    tok = token(emp)
    b = call('GET', f'/api/goal-sheets/{gs}/mid-year', tok)
    had = b['summary']['self' if side == 'Employee' else 'l1'] or {}
    boxes = {k: had.get(k) or v for k, v in BOXES.items()}
    call('PUT', f'/api/goal-sheets/{gs}/mid-year/{"self" if side == "Employee" else "l1"}/summary', tok, {'revision': b['revision'], **boxes})


def draft(gs: str, emp: str, side: str, skip: tuple[str, ...] = (), submit: bool = False, summary: bool = False) -> None:
    """Fill every KPI of one side but `skip` with the suggested level of its number (or the target), through the API; the
    five Tổng kết boxes too when it submits or `summary` (the page then Submits itself)."""
    if submit or summary:
        fill_summary(gs, emp, side)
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


def drawer(page: Page) -> Locator:
    return page.locator('[data-slot=sheet-content]')


def open_kpi(page: Page, code: str) -> Locator:
    """Open every KRA (more than 3 KRA start closed), then double-click the KPI row: its drawer slides in (decision 0027 B4)."""
    page.get_by_role('table', name='KRA của goal sheet').wait_for()                           # the page has loaded
    closed = page.get_by_role('button', name=re.compile('^Mở (?!comment|KPI)'))          # the open button of a KRA row
    while closed.count():
        closed.first.click()
    page.get_by_role('row').filter(has_text=code).last.get_by_role('cell').nth(2).dblclick()
    expect(drawer(page)).to_contain_text(code)
    return drawer(page)


def pick_level(page: Page, d: Locator, level: str) -> None:
    d.get_by_role('combobox', name='Mức').click()
    page.get_by_role('option', name=re.compile(f'^{level} ·')).click()


def submit(page: Page, button: str) -> None:
    page.get_by_role('button', name=button, exact=True).click()
    page.get_by_role('dialog', name=re.compile(f'^{button}')).get_by_role('button', name='Submit', exact=True).click()


@pytest.mark.ts('TS-36.1', 'TS-36.2')
def test_ts36_employee_self_rates_then_l1_moves_com03(page: Page, login):
    scenario('S-MY2026')                                        # 01/07/2026: COM-03 of EMP-022 = 15 giờ from the LMS
    draft('GS-2026-022', 'EMP-022', 'Employee', skip=('ACA-01',), summary=True)
    login('EMP-022', '/my-review')
    d = open_kpi(page, 'COM-03')
    block = d.get_by_role('region', name='Tiến độ giữa năm', exact=True)                            # one shape, label above value (CR-028)
    expect(block).to_contain_text('100%')
    expect(block).to_contain_text('Đạt mốc giữa năm')
    expect(block).to_contain_text('So với target cả năm')
    expect(block).to_contain_text('15 / 30 giờ (50%)')
    expect(d).to_contain_text('Mức gợi ý: 3A')
    expect(d.get_by_role('region', name='L1 đánh giá')).to_contain_text('L1 chưa đánh giá')                  # BR-36.7, CR-026
    d.get_by_role('button', name='Hủy').click()
    d = open_kpi(page, 'ACA-01')
    d.get_by_label('Achievement (Emp.)').fill('80')
    expect(d.get_by_role('region', name='Tiến độ', exact=True)).to_contain_text('100%')
    pick_level(page, d, '3A')
    d.get_by_role('button', name='Lưu', exact=True).click()
    expect(page.get_by_text('Đã lưu nháp ACA-01')).to_be_visible()
    d.get_by_role('button', name='Hủy').click()
    submit(page, 'Submit tự đánh giá')
    expect(page.locator('main').get_by_text('Self Rated', exact=True).first).to_be_visible()
    login('EMP-020', '/team-review')
    page.get_by_role('link', name='Cao Minh Quân').click()
    d = open_kpi(page, 'COM-03')
    d.get_by_label('Achievement (Manager)').fill('12')
    block = d.get_by_role('region', name='Tiến độ giữa năm', exact=True)
    expect(block).to_contain_text('80%')
    expect(block).to_contain_text('Chưa đạt mốc giữa năm')
    expect(block).to_contain_text('12 / 30 giờ (40%)')
    expect(d).to_contain_text('Mức gợi ý: 4B')


@pytest.mark.ts('TS-09.1')
def test_ts09_1_comments_between_l1_employee_and_campus_hr(page: Page, login):
    scenario('S-REQ2026')
    clock('2026-06-10')
    login('EMP-037', '/team-review/GS-2026-039')
    d = open_kpi(page, 'ACA-01')
    d.get_by_role('tab', name=re.compile('^Comment')).click()
    d.get_by_role('textbox', name='Comment của ACA-01').fill('Điểm dự giờ còn dưới chuẩn, em xem lại phần hoạt động nhóm.')
    d.get_by_role('button', name='Gửi: Comment của ACA-01').click()
    expect(d.get_by_role('list', name='Comment')).to_contain_text('Hoàng Gia Huy')
    d.get_by_role('button', name='Đóng', exact=True).first.click()
    page.get_by_role('button', name=re.compile('^Comment')).click()                       # the drawer of all comments
    drawer(page).get_by_role('textbox', name='Comment chung').fill('Nửa năm đầu em làm tốt phần giáo án.')
    expect(drawer(page)).to_contain_text('Gửi vào Comment chung')
    drawer(page).get_by_role('button', name='Gửi: Comment chung').click()
    expect(drawer(page).get_by_role('list', name='Comment')).to_contain_text('L1 Manager')
    login('EMP-039', '/my-review')
    d = open_kpi(page, 'ACA-01')
    d.get_by_role('tab', name=re.compile('^Comment')).click()
    expect(d.get_by_role('list', name='Comment')).to_contain_text('Điểm dự giờ còn dưới chuẩn')
    d.get_by_role('textbox', name='Comment của ACA-01').fill('Dạ em đã đăng ký dự giờ lại tháng 6.')
    d.get_by_role('button', name='Gửi: Comment của ACA-01').click()
    expect(d.get_by_role('list', name='Comment')).to_contain_text('Employee')
    login('EMP-041', '/goal-setting/GS-2026-039?tab=mid-year')
    page.get_by_role('button', name=re.compile('^Comment')).click()
    drawer(page).get_by_role('textbox', name='Comment chung').fill('Tháng 7 có khóa bồi dưỡng dự giờ.')
    drawer(page).get_by_role('button', name='Gửi: Comment chung').click()
    expect(drawer(page).get_by_role('list', name='Comment')).to_contain_text('Campus HR')
    page.keyboard.press('Escape')
    expect(page.get_by_role('button', name=re.compile('^Submit'))).to_have_count(0)        # menu 3: ratings read only
    draft('GS-2026-039', 'EMP-039', 'Employee', submit=True)
    draft('GS-2026-039', 'EMP-037', 'L1', submit=True)
    login('EMP-039', '/my-review')
    expect(page.locator('main').get_by_text('Manager Rated', exact=True).first).to_be_visible()
    page.get_by_role('button', name=re.compile('^Comment')).click()
    drawer(page).get_by_role('textbox', name='Comment chung').fill('Em cảm ơn thầy.')
    drawer(page).get_by_role('button', name='Gửi: Comment chung').click()
    expect(drawer(page).get_by_role('list', name='Comment')).to_contain_text('Em cảm ơn thầy.')
    told = call('GET', '/api/notifications', token('EMP-041'))
    assert any('vừa comment trên goal sheet Mid-Year' in n['body'] for n in (told['rows'] if isinstance(told, dict) else told))
    clock('2026-10-01')
    login('EMP-039', '/my-review')
    page.get_by_role('tab', name='Mid-Year').click()                                    # INC-7a: from 01/10 menu 6 opens Year-End first
    page.get_by_role('button', name=re.compile('^Comment')).click()
    expect(drawer(page).get_by_role('status')).to_contain_text('Comment Mid-Year đã khóa từ 01/10/2026')
    expect(drawer(page).get_by_role('button', name=re.compile('^Gửi'))).to_have_count(0)


@pytest.mark.ts('TS-31.1')
def test_ts31_1_mid_year_closed_by_the_system(page: Page, login):
    scenario('S-TS31')                                          # 01/08/2026, the close job ran
    login('EMP-038', '/my-review')
    end = page.get_by_role('list', name='Các bước Mid-Year').get_by_role('listitem').nth(2)       # CR-031: the flag is in the step
    expect(end).to_contain_text('Đã đóng 31/07/2026 · chưa hoàn tất')
    bar = page.get_by_role('status').filter(has_text='Hạn đánh giá Mid-Year')
    expect(bar).to_be_visible()                                                                     # CR-030 B1: the bar stays once closed
    expect(bar.locator('p[data-kind=lock]')).to_have_text('Mid-Year đã đóng ngày 31/07/2026: đánh giá đã khóa')   # CR-031 B3
    expect(bar.locator('p[data-kind=open]')).to_have_text('Comment mở tới hết 30/09/2026')
    expect(page.get_by_role('button', name='Submit tự đánh giá')).to_be_disabled()                  # rating locked, reason shown
    expect(page.get_by_text('Mid-Year đã đóng ngày 31/07/2026: rating Mid-Year đã khóa')).to_be_visible()
    login('EMP-037', '/team-review')
    expect(page.get_by_role('button', name=re.compile('Mid-Year chưa hoàn tất'))).to_contain_text('1')
    expect(page.get_by_role('row').filter(has_text='Vũ Thùy Dung')).to_contain_text('Mid-Year Completed')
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
    draft('GS-2026-080', 'EMP-046', 'L1', skip=('ACA-01',), summary=True)
    login('EMP-046', '/team-review')
    page.get_by_role('link', name='Vũ Thảo Nguyên').click()
    d = open_kpi(page, 'ACA-01')
    d.get_by_label('Achievement (Manager)').fill('80')
    pick_level(page, d, '3A')
    d.get_by_role('button', name='Lưu', exact=True).click()
    expect(page.get_by_text('Đã lưu nháp ACA-01')).to_be_visible()
    d.get_by_role('button', name='Hủy').click()
    submit(page, 'Submit đánh giá Mid-Year')
    expect(page.locator('main').get_by_text('Manager Rated', exact=True).first).to_be_visible()
