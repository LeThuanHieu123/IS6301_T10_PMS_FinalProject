"""CR-029 E2E (decision 0032): the table "Kết quả Mid-Year" has one level chip per cell (KRA | Trọng số | Tự đánh giá |
L1 đánh giá | Kết quả), no more chips per KPI; under it the block "Mức tổng Mid-Year" with the level big, its Vietnamese
name, the two sides and the ratio, and the note "reference only". Without both sides it waits. Menu 6 and menu 3, at 1440
and 375 px without a sideways scroll of the page. Only what is seen on the page; the levels come from the backend."""
import pytest
from playwright.sync_api import Page, expect
from test_inc6_midyear import draft, scenario

NO_PAGE_SCROLL = 'document.documentElement.scrollWidth - document.documentElement.clientWidth'


def _result(page: Page):
    page.get_by_role('tab', name='Tổng kết').click()
    return page.get_by_role('region', name='Kết quả Mid-Year', exact=True)


@pytest.mark.br('BR-47.4', 'BR-33.2')
def test_kra_levels_and_total_level_both_sides(page: Page, login):
    scenario('S-MYCLOSE2026')                                         # EMP-022 self 06/07, EMP-020 (L1) 10/07/2026
    login('EMP-022', '/my-review')
    res = _result(page)
    table = res.get_by_role('table', name='Kết quả Mid-Year theo KRA')
    expect(table.get_by_role('columnheader')).to_have_text(['#', 'KRA', 'Trọng số', 'Tự đánh giá', 'L1 đánh giá', 'Kết quả'])
    rows = table.locator('tbody tr')
    expect(rows).to_have_count(5)
    expect(rows.filter(has_text='KRA-04').locator('td:nth-child(n+3)')).to_have_text(['10%', '3A', '4B', '4A'])   # COM-03 only: 3,9 → 4A
    expect(rows.filter(has_text='KRA-09').locator('td').nth(5)).to_have_text('3A')       # 3A + 2B at 30 : 70 → 3A
    block = res.get_by_role('region', name='Mức tổng Mid-Year')
    expect(block).to_contain_text('3A')
    expect(block).to_contain_text('Đạt kỳ vọng')                                         # Rating_Scale "Nhãn (VN)"
    for text in ('Tự đánh giá 3A', 'L1 đánh giá 3A', 'Tỷ lệ 30 : 70', 'Chỉ để tham khảo, không tính vào final rating'):
        expect(block).to_contain_text(text)
    expect(res).not_to_contain_text('Điểm tổng tính ở Year-End')
    expect(res).not_to_contain_text('ACA-01')                                            # no chip per KPI any more
    assert page.evaluate(NO_PAGE_SCROLL) <= 0
    page.set_viewport_size({'width': 375, 'height': 812})
    expect(block).to_contain_text('Đạt kỳ vọng')
    assert page.evaluate(NO_PAGE_SCROLL) <= 0                                            # the table may scroll in its frame only
    login('EMP-027', '/goal-setting/GS-2026-022?tab=mid-year')                           # menu 3, Campus HR C01: same block
    page.set_viewport_size({'width': 1440, 'height': 900})
    block = _result(page).get_by_role('region', name='Mức tổng Mid-Year')
    expect(block).to_contain_text('Đạt kỳ vọng')
    expect(block).to_contain_text('Tỷ lệ 30 : 70')


@pytest.mark.br('BR-36.7', 'BR-47.3')
def test_the_block_waits_for_both_sides(page: Page, login):
    scenario('S-MY2026')                                              # 01/07/2026: EMP-022 has not rated yet
    draft('GS-2026-022', 'EMP-022', 'Employee')                       # every KPI has a level, not submitted
    login('EMP-022', '/my-review')
    res = _result(page)
    block = res.get_by_role('region', name='Mức tổng Mid-Year')
    expect(block).to_contain_text('Có kết quả khi cả hai bên đã Submit')
    expect(block).to_contain_text('Tự đánh giá')                                         # his own side, the L1 side not yet
    expect(block).not_to_contain_text('L1 đánh giá')
    expect(block).to_contain_text('Tỷ lệ 30 : 70')
    cells = res.locator('tbody tr').first.locator('td')
    expect(cells.nth(4)).to_have_text('—')
    expect(cells.nth(5)).to_have_text('—')
    login('EMP-020', '/team-review/GS-2026-022')                                         # the L1: nothing of the self side yet
    page.set_viewport_size({'width': 375, 'height': 812})
    block = _result(page).get_by_role('region', name='Mức tổng Mid-Year')
    expect(block).to_contain_text('Có kết quả khi cả hai bên đã Submit')
    expect(block).not_to_contain_text('Tự đánh giá')
    assert page.evaluate(NO_PAGE_SCROLL) <= 0
