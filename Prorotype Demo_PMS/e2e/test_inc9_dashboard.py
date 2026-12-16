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
    warn_bar = page.locator('main').get_by_role('status').filter(has_text='mức lệch guideline')
    expect(warn_bar).to_contain_text('2025 · Final (Post Norm)')
    assert not re.search(r'dung sai', page.locator('main').inner_text(), re.I)
    assert not re.search(r'\d+,\d+ nhân viên', warn_bar.inner_text())
    with page.expect_download() as file:
        page.get_by_role('button', name='Xuất Excel').click()
    assert re.fullmatch(r'D7-\d{4}\.xlsx', file.value.suggested_filename)

    login('EMP-020', '/dashboard/reports/D9?year=2026&employee=EMP-022')
    result = page.get_by_role('table', name='Kết quả theo chu kỳ').get_by_role('row').filter(has_text='EMP-022')
    expect(result.get_by_role('cell', name='7.7580', exact=True)).to_be_visible()

    login('EMP-022', '/dashboard?year=2025')
    ov_tiles = page.get_by_role('list', name='Kết quả theo chu kỳ')
    expect(ov_tiles.get_by_role('listitem').filter(has_text='Final rating')).to_be_visible()
    expect(ov_tiles.get_by_role('listitem').filter(has_text='Điểm sau chuẩn hóa')).to_have_count(0)
    ov_table = page.get_by_role('table', name='Kết quả theo chu kỳ')
    for col in ('Điểm trước chuẩn hóa', 'Mức chuẩn hóa (%)', 'Điểm sau chuẩn hóa'):
        expect(ov_table.get_by_role('columnheader', name=col, exact=True)).to_have_count(0)
    expect(page.get_by_role('link', name='D9 · Kết quả và lịch sử cá nhân', exact=True)).to_be_visible()
    expect(page.get_by_role('link', name='D5 · Chênh lệch Self và L1')).to_have_count(0)
    page.get_by_role('link', name='D9 · Kết quả và lịch sử cá nhân', exact=True).click()
    expect(page.get_by_role('heading', name='D9 · Kết quả và lịch sử cá nhân')).to_be_visible()
    d9_table = page.get_by_role('table', name='Kết quả theo chu kỳ')
    expect(d9_table.get_by_role('columnheader', name='Giai đoạn', exact=True)).to_be_visible()
    expect(d9_table).to_contain_text('Closed')
    expect(page.get_by_role('list', name='Kết quả theo chu kỳ').get_by_role('listitem')
           .filter(has_text='Điểm sau chuẩn hóa')).to_have_count(0)
    for col in ('Điểm trước chuẩn hóa', 'Mức chuẩn hóa (%)', 'Điểm sau chuẩn hóa'):
        expect(d9_table.get_by_role('columnheader', name=col, exact=True)).to_have_count(0)
    page.goto(WEB + '/dashboard/reports/D5?year=2025')
    expect(page.get_by_role('alert')).to_contain_text('PM-37')

    login('EMP-004', '/dashboard/reports/D9?year=2025')
    corp_table = page.get_by_role('table', name='Kết quả theo chu kỳ')
    for col in ('Điểm trước chuẩn hóa', 'Mức chuẩn hóa (%)', 'Điểm sau chuẩn hóa'):
        expect(corp_table.get_by_role('columnheader', name=col, exact=True)).to_be_visible()
