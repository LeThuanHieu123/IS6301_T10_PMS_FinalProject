"""Dashboard entry points and read-only reports are usable with the demo actors."""
import re

import pytest
from conftest import WEB
from playwright.sync_api import expect
from test_inc6_midyear import scenario


@pytest.mark.ts('TS-20.1')
def test_overview_actor_tabs_reports_and_excel(page, login):
    scenario('S-YELATE2026')
    login('EMP-041', '/dashboard')
    expect(page.get_by_role('heading', name='Overview')).to_be_visible()
    expect(page.get_by_role('tab', name='Campus HR')).to_be_visible()
    expect(page.get_by_role('tab', name='Của tôi')).to_be_visible()
    page.get_by_role('link', name='D7 · Phân bố rating', exact=True).click()
    expect(page.get_by_role('heading', name='D7 · Phân bố rating')).to_be_visible()
    page.get_by_role('combobox', name='So sánh với chu kỳ').click()
    page.get_by_role('option', name='2025').click()
    expect(page.get_by_role('heading', name='Phân bố 2025')).to_be_visible()
    with page.expect_download() as file:
        page.get_by_role('button', name='Xuất Excel').click()
    assert re.fullmatch(r'D7-\d{4}\.xlsx', file.value.suggested_filename)

    login('EMP-020', '/dashboard/reports/D9?year=2026&employee=EMP-022')
    result = page.get_by_role('table', name='Kết quả theo chu kỳ').get_by_role('row').filter(has_text='EMP-022')
    expect(result.get_by_role('cell', name='7.7580', exact=True)).to_be_visible()

    login('EMP-022', '/dashboard')
    expect(page.get_by_role('link', name='D9 · Kết quả và lịch sử cá nhân', exact=True)).to_be_visible()
    expect(page.get_by_role('link', name='D5 · Chênh lệch Self và L1')).to_have_count(0)
    page.get_by_role('link', name='D9 · Kết quả và lịch sử cá nhân', exact=True).click()
    expect(page.get_by_role('heading', name='D9 · Kết quả và lịch sử cá nhân')).to_be_visible()   # the Overview has a "Chu kỳ" select too
    page.get_by_role('combobox', name='Chu kỳ', exact=True).click()
    page.get_by_role('option', name='2025').click()
    expect(page.get_by_role('table', name='Kết quả theo chu kỳ')).to_contain_text('Closed')
    page.goto(WEB + '/dashboard/reports/D5?year=2025')
    expect(page.get_by_role('alert')).to_contain_text('PM-37')
