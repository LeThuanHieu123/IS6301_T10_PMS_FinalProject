"""CR-031 E2E (decision 0034 B0 - B4, C3, C5) on the published cycle 2025 (GS-2025-022, published 12/12/2025):
- the steps say where the review stands (4 Year-End steps, all done, "Đã công bố 12/12/2025"); no status strip under them;
- the deadline bar ends with the lines "đã khóa", each with a lock;
- "Xem kết quả" on the step "Công bố" opens the tab Tổng kết at "Kết quả Year-End";
- that block reads in the order it is computed: KRA table → total cards → final rating; the old card "Kết quả cuối cùng" is
  gone; the L1 opens "Xem chi tiết chuẩn hóa" (aria-expanded) and reads the computation; the employee has no button, no %."""
import re

from playwright.sync_api import Page, expect
from test_inc6_midyear import scenario

GS25 = 'GS-2025-022'


def _year_end(page: Page) -> None:
    page.get_by_role('tab', name='Year-End', exact=True).click()


def _before(page: Page, a, b) -> bool:
    return page.evaluate('([a, b]) => !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING)',
                         [a.element_handle(), b.element_handle()])


def test_published_steps_bar_and_result_for_the_l1(page: Page, login):
    scenario('S-YE2026L1')                                      # 05/11/2026; the cycle 2025 is published and closed
    login('EMP-020', f'/team-review/{GS25}')
    _year_end(page)
    main = page.locator('main')
    s = page.get_by_role('list', name='Các bước Year-End').get_by_role('listitem')
    expect(s).to_have_count(4)
    for i in range(4):
        expect(s.nth(i)).to_have_attribute('data-state', 'done')
    expect(s.nth(3)).to_contain_text('Đã công bố 12/12/2025')
    expect(main.locator('p[role=status]')).to_have_count(0)                             # no strip under the steps (B0)
    expect(main).not_to_contain_text('chờ chuẩn hóa')                                    # the bug of A1
    bar = main.get_by_role('status').filter(has_text='Hạn đánh giá Year-End')
    expect(bar.locator('p[data-kind=lock] svg').first).to_be_visible()                  # lock lines in the bar (B3)
    s.nth(3).get_by_role('button', name='Xem kết quả').click()
    expect(page.get_by_role('tablist', name='Nội dung Year-End').get_by_role('tab', name=re.compile('^Tổng kết'))) \
        .to_have_attribute('aria-selected', 'true')
    res = page.get_by_role('region', name='Kết quả Year-End')
    expect(res).to_be_focused()
    table = res.get_by_role('table', name='Kết quả Year-End theo KRA')
    totals = res.get_by_role('group', name='Điểm tổng')
    final = res.get_by_role('region', name='Final rating')
    expect(totals.locator('dl')).to_have_count(3)
    expect(totals).to_contain_text('Trước chuẩn hóa (20 : 80)')
    assert _before(page, table, totals) and _before(page, totals, final)                # read in the order it is computed
    expect(main).not_to_contain_text('Kết quả cuối cùng')
    expect(final).to_contain_text('Sau chuẩn hóa, công bố 12/12/2025')
    more = final.get_by_role('button', name='Xem chi tiết chuẩn hóa')
    expect(more).to_have_attribute('aria-expanded', 'false')
    detail = page.locator(f'[id="{more.get_attribute("aria-controls")}"]')
    expect(detail).to_be_hidden()
    more.click()
    expect(more).to_have_attribute('aria-expanded', 'true')
    expect(detail).to_be_visible()
    expect(detail).to_contain_text('Mức chuẩn hóa của pool')
    expect(detail).to_contain_text(re.compile(r'Điểm sau chuẩn hóa: \d\.\d{4} × \(1 [+−] \d+(\.\d)?%\) = \d+\.\d{4} → \d[AB]'))


def test_published_result_for_the_employee_has_no_detail_nor_percent(page: Page, login):
    scenario('S-YE2026L1')
    login('EMP-022', '/my-review?cycle=CYC-2025')
    _year_end(page)
    page.get_by_role('tablist', name='Nội dung Year-End').get_by_role('tab', name=re.compile('^Tổng kết')).click()
    res = page.get_by_role('region', name='Kết quả Year-End')
    final = res.get_by_role('region', name='Final rating')
    expect(final).to_be_visible()
    expect(final.get_by_role('button', name='Xem chi tiết chuẩn hóa')).to_have_count(0)
    expect(final).not_to_contain_text('%')
    expect(res.get_by_role('group', name='Điểm tổng').locator('dl')).to_have_count(2)  # self total, L1 total only (C3)
    expect(res).not_to_contain_text('Trước chuẩn hóa')
