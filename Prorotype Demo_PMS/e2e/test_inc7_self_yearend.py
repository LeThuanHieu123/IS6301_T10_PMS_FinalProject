"""INC-7a E2E (plan section 8, rule 5; brief INC-07 "INC-7a" AC-a10): main path of TS-10.1 (menu 6 tab Year-End), TS-34.1
(files of the employee at Year-End) and TS-18.1 (Gia hạn tự đánh giá at menu 3) with the accounts of the brief. Other
branches are API tests in backend/tests/test_inc7_self_*.py. The starting state is the scenario S-YE2026 (15/10/2026);
KPIs the test does not type are saved as a draft through the API first (same endpoint as the button Lưu of the drawer)."""
import re

import pytest
from conftest import token
from playwright.sync_api import Page, expect
from test_inc6_midyear import call, clock, drawer, open_kpi, pick_level, scenario, submit

GS = 'GS-2026-022'


def draft_year_end(emp: str, gs: str, skip: tuple[str, ...] = ()) -> None:
    """Every KPI of the Year-End self rating but `skip`, with the suggested level of its number (or the target)."""
    tok = token(emp)
    b = call('GET', f'/api/goal-sheets/{gs}/year-end', tok)
    lines = []
    for k in b['kras']:
        for p in k['kpis']:
            if p['kpi_code'] in skip:
                continue
            value = (p['self'] or {}).get('achievement') or p['target']
            hint = call('POST', f'/api/goal-sheets/{gs}/year-end/suggest', tok, {'side': 'Employee', 'kpi_code': p['kpi_code'], 'achievement': value})
            lines.append({'kpi_code': p['kpi_code'], 'achievement': value, 'level': hint['suggested']})
    call('PUT', f'/api/goal-sheets/{gs}/year-end/self', tok, {'revision': b['revision'], 'lines': lines})


SUMMARY_YE = {'achievements': 'Thành tích cả năm mẫu', 'strengths': 'Điểm mạnh mẫu', 'challenges': 'Khó khăn mẫu',
              'improvements': 'Cần cải thiện mẫu', 'action_plan': 'Kế hoạch năm tới mẫu'}


def fill_summary_ye(gs: str, emp: str, side: str) -> None:
    """BR-47.5 (CR-030): the five nhận xét tổng kết of a side are required for its Year-End Submit; fill them through the API."""
    tok = token(emp)
    b = call('GET', f'/api/goal-sheets/{gs}/year-end', tok)
    path = 'self' if side == 'Employee' else 'l1'
    call('PUT', f'/api/goal-sheets/{gs}/year-end/{path}/summary', tok, {'revision': b['revision'], **SUMMARY_YE})


@pytest.mark.ts('TS-10.1')
def test_ts10_1_employee_self_rates_year_end(page: Page, login):
    scenario('S-YE2026')                                         # 15/10/2026: COM-03 of EMP-022 = 36 giờ from the LMS
    draft_year_end('EMP-022', GS, skip=('COM-02',))
    fill_summary_ye(GS, 'EMP-022', 'Employee')
    login('EMP-022', '/my-review')
    expect(page.get_by_role('tab', name='Year-End')).to_have_attribute('data-state', 'active')     # Year-End opens first
    expect(page.locator('main')).to_contain_text('Tỷ lệ tính điểm Year-End: Tự đánh giá 30% · L1 70%')
    expect(page.get_by_role('button', name=re.compile('^Comment'))).to_have_count(0)               # BR-37.1
    d = open_kpi(page, 'COM-03')
    expect(d.get_by_role('region', name='Tiến độ', exact=True)).to_contain_text('120%')            # one word in the drawer (CR-028 B8)
    expect(d).to_contain_text('Mức gợi ý: 1B')
    expect(d.get_by_role('region', name='L1 đánh giá')).to_contain_text('Hiện sau khi công bố')     # BR-36.1, BR-36.7
    d.get_by_role('button', name='Hủy').click()
    d = open_kpi(page, 'COM-02')
    d.get_by_label('Achievement (Emp.)').fill('95')
    expect(d).to_contain_text('Mức gợi ý: 3A')
    pick_level(page, d, '3A')
    d.get_by_role('button', name='Lưu', exact=True).click()
    expect(page.get_by_text('Đã lưu nháp COM-02')).to_be_visible()
    d.get_by_role('button', name='Hủy').click()
    submit(page, 'Submit tự đánh giá Year-End')
    expect(page.locator('main').get_by_text('Year-End Self Rated', exact=True).first).to_be_visible()
    expect(page.get_by_role('button', name='Submit tự đánh giá Year-End')).to_have_count(0)        # locked (DR-11)


@pytest.mark.ts('TS-34.1')
def test_ts34_1_files_on_a_kpi_at_year_end(page: Page, login):
    scenario('S-YE2026')
    login('EMP-022', '/my-review')
    d = open_kpi(page, 'ACA-01')
    d.locator('input[type=file]').first.set_input_files(files=[{'name': 'du_gio.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF-1.4 du gio'}])
    expect(page.get_by_text('Đã tải du_gio.pdf')).to_be_visible()
    expect(d).to_contain_text('du_gio.pdf')
    d.locator('input[type=file]').first.set_input_files(files=[{'name': 'chay.exe', 'mimeType': 'application/octet-stream', 'buffer': b'MZ'}])
    expect(page.get_by_text(re.compile('chỉ nhận PDF, Word, Excel, PowerPoint'))).to_be_visible()   # BR-46.3


@pytest.mark.ts('TS-18.1')
def test_ts18_1_campus_hr_extends_the_due_date(page: Page, login):
    scenario('S-YE2026')
    clock('2026-10-28')
    login('EMP-027', f'/goal-setting/{GS}')
    page.get_by_role('button', name='Gia hạn tự đánh giá').click()
    form = drawer(page)
    expect(form).to_contain_text('Đã dùng 0 / 5 ngày làm việc; muộn nhất 06/11/2026')
    form.get_by_label('Hạn mới').fill('2026-11-09')
    form.get_by_label('Lý do').fill('Nghỉ ốm 3 ngày, có giấy của bệnh viện')
    form.get_by_role('button', name='Gia hạn', exact=True).click()
    expect(form).to_contain_text('Muộn nhất 06/11/2026')                                            # DR-30
    form.get_by_label('Hạn mới').fill('2026-11-04')
    form.get_by_role('button', name='Gia hạn', exact=True).click()
    expect(page.get_by_text('Đã gia hạn tự đánh giá của Cao Minh Quân tới 04/11/2026')).to_be_visible()
    page.get_by_role('tab', name='History').click()
    expect(page.locator('main')).to_contain_text('31/10/2026 → 04/11/2026')
    login('EMP-022', '/my-review')
    expect(page.locator('main')).to_contain_text('Submit được tới hết 04/11/2026 (đã gia hạn từ 31/10/2026)')
