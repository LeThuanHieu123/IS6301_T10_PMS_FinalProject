"""CR-032 E2E (giao diện, không đổi luật):
- B1: the block "Tiến độ đánh giá" of the side being rated is two number cards side by side (StatCard, like menu 2.2, 3, 4),
  same height, with no progress bar (the bar made it look like the frame of steps);
- B2: a goal sheet of menu 3 has the tabs Mục tiêu → Thông tin → Mid-Year → Year-End → History and opens on Mục tiêu;
- B3: the link ?tab=year-end (menu 4) still opens Year-End."""
import re

import pytest
from playwright.sync_api import Page, expect
from test_inc6_midyear import scenario

GS = 'GS-2026-022'
TABS = ['Mục tiêu', 'Thông tin', 'Mid-Year', 'Year-End', 'History']


@pytest.mark.ts('TS-36.1')
def test_rating_progress_is_two_number_cards_without_a_bar(page: Page, login):
    scenario('S-MY2026')                                                              # 01/07/2026: EMP-022 has not rated yet
    page.set_viewport_size({'width': 1280, 'height': 800})                            # the demo laptop
    login('EMP-022', '/my-review')
    block = page.get_by_role('region', name='Tiến độ đánh giá')
    cards = block.locator(':scope > div')
    expect(cards).to_have_count(2)
    expect(cards.nth(0)).to_contain_text('KPI đã đánh giá')
    expect(cards.nth(0)).to_contain_text(re.compile(r'0 / 11\s*KPI'))
    expect(cards.nth(0)).to_contain_text('Còn 11 KPI chưa đánh giá')
    expect(cards.nth(1)).to_contain_text('Nhận xét tổng kết')
    expect(cards.nth(1)).to_contain_text(re.compile(r'0 / 5\s*nhận xét'))
    expect(cards.nth(1)).to_contain_text('Còn 5 nhận xét bắt buộc chưa điền')
    expect(block.get_by_role('progressbar')).to_have_count(0)                         # B1: no bar in the block
    a, b = cards.nth(0).bounding_box(), cards.nth(1).bounding_box()
    assert abs(a['y'] - b['y']) <= 1 and a['x'] < b['x']                              # side by side
    assert abs(a['height'] - b['height']) <= 1                                        # same height
    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')  # no sideways scroll at 1280


def _tabs(page: Page, name: str | None = None):
    """The tabs of the goal sheet (the first row of tabs of the page; the blocks under it have their own)."""
    row = page.locator('main [role=tablist]').first
    return row.get_by_role('tab', name=name, exact=True) if name else row.get_by_role('tab')


@pytest.mark.ts('TS-36.1')
def test_goal_sheet_tabs_in_order_and_opens_on_muc_tieu(page: Page, login):
    scenario('S-MY2026')
    for who in ('EMP-022', 'EMP-027'):                                                # the employee himself, the Campus HR
        login(who, f'/goal-setting/{GS}')
        expect(_tabs(page)).to_have_text(TABS)                                         # B2: the order for every role
        expect(_tabs(page, 'Mục tiêu')).to_have_attribute('aria-selected', 'true')
    login('EMP-027', f'/goal-setting/{GS}?tab=year-end')                              # B3: the link of menu 4
    expect(_tabs(page)).to_have_text(TABS)
    expect(_tabs(page, 'Year-End')).to_have_attribute('aria-selected', 'true')
    login('EMP-027', f'/goal-setting/{GS}?tab=mid-year')
    expect(_tabs(page, 'Mid-Year')).to_have_attribute('aria-selected', 'true')
