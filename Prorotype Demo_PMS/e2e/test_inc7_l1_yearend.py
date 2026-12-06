"""INC-7b E2E (plan section 8, rule 5; brief INC-07 "INC-7b" AC-b12): main path of TS-10.2 + Submit (menu 5 tab Year-End, L1
EMP-020) with the score before normalization, and TS-28.1 (Campus HR EMP-027 talks with the L1 at menu 3, the employee never
sees it). Other branches are API tests in backend/tests/test_inc7_l1_*.py. Start: scenario S-YE2026L1 (05/11/2026); the KPIs
the test does not type are saved as a draft through the API first with the L1 numbers of sheet Sample_Calculation."""
import re

import pytest
from conftest import token
from playwright.sync_api import Page, expect
from test_inc6_midyear import call, drawer, open_kpi, pick_level, scenario, submit
from test_inc7_self_yearend import fill_summary_ye

GS = 'GS-2026-022'
SAMPLE_L1 = {'ACA-01': (86, '2A'), 'ACA-02': (95, '3A'), 'ACA-03': (0.9, '2A'), 'ACA-04': (33, '2A'), 'COM-01': (4.5, '2A'),
             'COM-02': (90, '3B'), 'COM-03': (36, '1B'), 'VB-01': (4.5, '2A'), 'VB-02': (4, '3A'), 'VB-03': (5, '1A'), 'VB-04': (95, '3B')}


def draft_l1(skip: str = 'COM-02') -> None:
    """The L1 side of Sample_Calculation but `skip`; a level away from the suggestion carries a short nhận xét."""
    tok = token('EMP-020')
    b = call('GET', f'/api/goal-sheets/{GS}/year-end', tok)
    lines = []
    for code, (value, level) in SAMPLE_L1.items():
        if code == skip:
            continue
        hint = call('POST', f'/api/goal-sheets/{GS}/year-end/suggest', tok, {'side': 'L1', 'kpi_code': code, 'achievement': value})
        lines.append({'kpi_code': code, 'achievement': value, 'level': level,
                      'note': None if hint['suggested'] == level else 'Theo minh chứng cả năm.'})
    call('PUT', f'/api/goal-sheets/{GS}/year-end/l1', tok, {'revision': b['revision'], 'lines': lines})


@pytest.mark.ts('TS-10.2')
def test_ts10_2_l1_rates_year_end_and_gets_the_score(page: Page, login):
    scenario('S-YE2026L1')                                       # 05/11/2026: EMP-022 self-rated with Sample_Calculation
    draft_l1()
    fill_summary_ye(GS, 'EMP-020', 'L1')                         # BR-47.5
    login('EMP-020', f'/team-review/{GS}')
    expect(page.get_by_role('tab', name='Year-End')).to_have_attribute('data-state', 'active')
    expect(page.locator('main')).to_contain_text('Submit được tới hết 15/12/2026')
    d = open_kpi(page, 'COM-02')
    l1 = d.get_by_label('Achievement (Manager)')
    expect(l1).to_have_value('95')                                                                  # prefilled (BR-18.2)
    l1.fill('90')
    expect(d).to_contain_text('Mức gợi ý: 4A')
    pick_level(page, d, '3B')
    d.get_by_label('Nhận xét').fill('L1 đổi từ 4A lên 3B: 2 khiếu nại trễ do lỗi hệ thống email, không do giáo viên')
    d.get_by_role('button', name='Lưu', exact=True).click()
    expect(page.get_by_text('Đã lưu nháp COM-02')).to_be_visible()
    d.get_by_role('button', name='Hủy').click()
    submit(page, 'Submit đánh giá Year-End')
    expect(page.locator('main').get_by_text('Pre-Normalized', exact=True).first).to_be_visible()
    expect(page.get_by_role('button', name='Submit đánh giá Year-End')).to_have_count(0)            # locked (BR-37.3)
    page.get_by_role('tab', name='Tổng kết').click()
    score = page.get_by_role('region', name='Kết quả Year-End').get_by_role('group', name='Điểm tổng')   # CR-031 B4
    expect(score).to_contain_text('7.7580')
    expect(score).to_contain_text('8.0800')
    expect(score).to_contain_text('7.6200')


@pytest.mark.ts('TS-28.1')
def test_ts28_1_campus_hr_and_l1_talk_at_menu_3(page: Page, login):
    scenario('S-YE2026L1')
    draft_l1(skip='')
    fill_summary_ye(GS, 'EMP-020', 'L1')
    tok = token('EMP-020')
    b = call('GET', f'/api/goal-sheets/{GS}/year-end', tok)
    call('POST', f'/api/goal-sheets/{GS}/year-end/l1/submit', tok, {'revision': b['revision'], 'lines': []})
    login('EMP-027', f'/goal-setting/{GS}?tab=year-end')
    page.get_by_role('button', name=re.compile('^Trao đổi với HR')).click()
    t = drawer(page)
    t.get_by_label('Nội dung trao đổi').fill('Vì sao COM-02 lên 3B khi gợi ý 4A?')
    t.get_by_role('button', name='Gửi', exact=True).click()
    expect(page.get_by_text('Đã gửi trao đổi')).to_be_visible()
    expect(t).to_contain_text('Quách Thị Phương')
    login('EMP-022', '/my-review')
    expect(page.get_by_role('button', name=re.compile('^Trao đổi với HR'))).to_have_count(0)        # never the employee
