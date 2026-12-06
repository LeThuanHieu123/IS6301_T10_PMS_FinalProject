"""CR-033 E2E (decision 0035 B1, B4 - B10): menu 4 for Corporate HR EMP-004 and the tab row of a goal sheet at menu 3.
- tabs "Bảng chuẩn hóa" → "Cài đặt chuẩn hóa" → "Lịch sử chuẩn hóa"; selectors "Campus" (C01 · name) then "Chu kỳ"; no word
  "pool" anywhere on the page; tab Cài đặt read only with "Sửa" opening the drawer, also before normalization opens;
- 10 level cards in 2 rows × 5 at 1440 px, three lines "nhân viên · %" (CR-034 B8), no line broken or cut;
- the warning icon on the tab, the bar under the tabs closes with X and opens again from the tab, whole people per line;
- Publish: one idea per line, the reason only when people still have no level, "Xem trong bảng" filters the table,
  publish with the reason; the BR-44.5 case only tells why, with a single Đóng;
- menu 3: the button "Xem hạn Mid-Year" sits on the row of the tabs of the goal sheet."""
import re

import pytest
from playwright.sync_api import Page, expect
from test_inc6_midyear import scenario

KEEP = 'Điểm campus sát bell curve chuẩn, giữ nguyên'


def _campus(page: Page, code: str) -> None:
    page.get_by_role('combobox', name='Campus').click()
    page.get_by_role('option', name=re.compile(rf'^{code}\b')).click()           # the option shows "C04 · name"


def _no_pool(page: Page) -> None:
    text = page.locator('main').inner_text()
    assert not re.search(r'\bpool\b', text, re.IGNORECASE), [x for x in text.splitlines() if re.search('pool', x, re.I)]


@pytest.mark.br('BR-24.2', 'BR-27.1', 'BR-44.4')
@pytest.mark.req('PM-34', 'PM-36', 'DR-25')
def test_board_tabs_cards_warning_bar_and_publish_box(page: Page, login):
    scenario('S-YELATE2026')                                                    # 16/12/2026: every campus in Normalization
    login('EMP-004', '/normalization')
    main = page.locator('main')
    tabs = main.get_by_role('tab')
    expect(tabs).to_have_count(3)
    for i, name in enumerate(('Bảng chuẩn hóa', 'Cài đặt chuẩn hóa', 'Lịch sử chuẩn hóa')):
        expect(tabs.nth(i)).to_contain_text(name)
    expect(main.get_by_role('combobox', name='Campus')).to_contain_text(re.compile(r'^C01 · '))
    expect(main.get_by_role('combobox', name='Chu kỳ')).to_be_visible()
    expect(main.get_by_role('button', name='Settings')).to_have_count(0)
    _no_pool(page)

    cards = page.get_by_role('group', name='Lọc nhân viên theo mức').get_by_role('button')
    expect(cards).to_have_count(10)
    tops = cards.evaluate_all('bs => bs.map(b => Math.round(b.getBoundingClientRect().top))')
    assert len(set(tops)) == 2 and tops.count(tops[0]) == 5, tops                        # 2 rows × 5 at 1440 px (B9)
    bad = cards.evaluate_all('bs => bs.flatMap(b => [b, ...b.querySelectorAll("dt, dd")]).filter(e => e.scrollWidth > e.clientWidth + 1'
                             ' || (e.tagName !== "BUTTON" && e.getBoundingClientRect().height > 26)).length')
    assert bad == 0                                                                       # nothing cut, no line broken
    expect(cards.first).to_contain_text('Ideal (Standard)')
    expect(cards.first).to_contain_text(re.compile(r'Actual \(Pre Norm\)\s*\d+ nhân viên · '))
    expect(cards.first).to_contain_text('Final (Post Norm)')

    board_tab = tabs.nth(0)
    expect(board_tab.get_by_role('img', name='Có mức lệch guideline')).to_be_visible()   # amber chip, no number (CR-034 B2)
    bar = main.get_by_role('status').filter(has_text='mức lệch guideline')
    expect(bar).to_contain_text('chỉ cảnh báo, không chặn publish')
    first = bar.locator('p').nth(1).inner_text()
    assert re.match(r'^\d[AB]: Ideal \d+ nhân viên \(.+\) · Actual \d+ nhân viên \(.+\) · Final \d+ nhân viên \(.+\)$', first), first
    bar.get_by_role('button', name='Đóng').click()
    expect(bar).to_have_count(0)
    board_tab.click()
    expect(main.get_by_role('status').filter(has_text='mức lệch guideline')).to_be_visible()
    legend = page.get_by_role('list', name='Chú thích').get_by_role('listitem')
    expect(legend).to_have_text(['Ideal (Standard)', 'Actual (Pre Norm)', 'Final (Post Norm)'])

    page.get_by_role('button', name='Publish').click()
    box = page.get_by_role('dialog')
    lines = box.get_by_role('listitem')
    expect(lines).to_have_count(3)                                                        # one idea per line (A3c)
    expect(lines.nth(0)).to_have_text('19 nhân viên trong campus C01')
    expect(lines.nth(1)).to_have_text('0 nhân viên đã áp mức')
    expect(lines.nth(2)).to_contain_text('19 nhân viên chưa áp mức → giữ nguyên điểm (No Change 0%)')
    expect(box).to_contain_text('Sau publish nhân viên thấy kết quả, không chuẩn hóa lại được.')
    box.get_by_role('button', name='Publish').click()
    expect(box.get_by_text('Nhập lý do')).to_be_visible()                                # BR-24.2 under the field
    box.get_by_role('button', name='Xem trong bảng').click()
    expect(page.get_by_role('dialog')).to_have_count(0)
    rows = page.get_by_role('table', name='Nhân viên trong campus').locator('tbody tr')
    expect(rows.first).to_contain_text('Pre-Normalized')                                 # filter "Áp mức" = Chưa áp mức
    expect(rows.filter(has_not_text='Pre-Normalized')).to_have_count(0)
    page.get_by_role('button', name='Publish').click()
    box = page.get_by_role('dialog')
    box.get_by_label('Lý do giữ nguyên điểm').fill(KEEP)
    box.get_by_role('button', name='Publish').click()
    expect(page.get_by_text('Đã publish campus C01 (19 nhân viên)')).to_be_visible()
    expect(main.get_by_role('button', name='Publish')).to_have_count(0)
    page.get_by_role('tab', name='Lịch sử chuẩn hóa').click()
    expect(main).to_contain_text('Campus C01')
    expect(main).to_contain_text(KEEP)
    _no_pool(page)
    page.get_by_role('tab', name='Cài đặt chuẩn hóa').click()
    expect(page.get_by_role('region', name='Guideline distribution')).to_be_visible()
    expect(main).to_contain_text('Số nhân viên tối thiểu của campus')
    _no_pool(page)
    expect(main.get_by_role('button', name='Sửa')).to_be_disabled()                       # C01 published: read only (CR-034 B4)
    _campus(page, 'C02')
    main.get_by_role('button', name='Sửa').click()
    expect(page.get_by_role('dialog')).to_contain_text('Cài đặt chuẩn hóa')


@pytest.mark.br('BR-44.5')
@pytest.mark.ts('TS-32.2')
def test_publish_box_only_tells_why_while_someone_waits_for_the_l1(page: Page, login):
    scenario('S-NORM1212')                                                      # 12/12/2026: C04 EMP-059 still waits for her L1
    login('EMP-004', '/normalization')
    _campus(page, 'C04')
    page.get_by_role('button', name='Publish').click()
    box = page.get_by_role('dialog')
    expect(box).to_contain_text('Chưa publish được campus C04')
    expect(box.get_by_role('listitem')).to_have_text(['1 nhân viên chưa có L1 rating', 'L1 còn hạn đánh giá tới 15/12/2026'])
    foot = box.locator('[data-slot=dialog-footer]')                                       # the X is "Đóng" too (CR-034 B5)
    expect(foot.get_by_role('button', name='Đóng', exact=True)).to_be_visible()
    expect(box.get_by_role('button', name='Publish')).to_have_count(0)
    expect(box).not_to_contain_text('EMP-059')


@pytest.mark.req('PM-36')
def test_settings_tab_works_before_the_campus_opens_normalization(page: Page, login):
    scenario('S-YE2026L1')                                                      # 05/11/2026: the cycles are still in Year-End
    login('EMP-004', '/normalization')
    main = page.locator('main')
    expect(main).to_contain_text('Campus chưa mở chuẩn hóa')
    main.get_by_role('tab', name='Cài đặt chuẩn hóa').click()
    main.get_by_role('button', name=re.compile('^Danh mục mức chuẩn hóa')).click()       # a frame closed at first (CR-034 B6)
    expect(page.get_by_role('table', name='Danh mục mức chuẩn hóa')).to_contain_text('NL-000')
    _no_pool(page)


def test_menu_3_deadline_button_is_on_the_tab_row(page: Page, login):
    scenario('S-YE2026L1')
    login('EMP-004', '/goal-setting/GS-2026-022?tab=mid-year')
    main = page.locator('main')
    bar = main.get_by_role('status').filter(has_text='Hạn đánh giá Mid-Year')
    bar.get_by_role('button', name='Đóng').click()
    button = main.get_by_role('button', name='Xem hạn Mid-Year')
    expect(button).to_be_visible()
    expect(main.locator('[data-slot=tab-aside]').get_by_role('button', name='Xem hạn Mid-Year')).to_have_count(1)
    tabs, mine = main.get_by_role('tablist').first.bounding_box(), button.bounding_box()
    assert abs((tabs['y'] + tabs['height'] / 2) - (mine['y'] + mine['height'] / 2)) < 12      # the same row as the tabs
    button.click()
    expect(main.get_by_role('status').filter(has_text='Hạn đánh giá Mid-Year')).to_be_visible()
