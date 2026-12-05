"""CR-028 vòng 2 E2E (decision 0031 E5, E6): the tags of a KPI (Cộng dồn trong năm, Automation / Manual) sit on the head line
of the frame KPI, on the right next to the open / close mark, in Indigo, and nowhere else in the drawer (E5); the steps
Tự đánh giá → L1 đánh giá → Hoàn tất are the first frame of the Mid-Year block (under the notice bar of the deadlines while
it is open, decision 0032 E2), full width, and every step says in words
whether it is done, waiting now, not reached yet or was not submitted before closing (E6). Only what the page shows."""
import re

import pytest
from conftest import token
from playwright.sync_api import Locator, Page, expect
from test_inc6_midyear import call, draft, open_kpi, scenario

INDIGO, ROSE = 'rgb(55, 48, 163)', 'rgb(190, 24, 93)'


def kpi_head(d: Locator) -> Locator:
    """The button over the head of the frame KPI (the second frame; the first is KRA)."""
    return d.locator('h3 > button[aria-expanded]').nth(1)


def pick(gs: str, emp: str, cumulative: str, auto: str) -> str:
    """The code of a KPI of the goal sheet with these flags (read from the API, so the test does not guess the data)."""
    b = call('GET', f'/api/goal-sheets/{gs}/mid-year', token(emp))
    return next(p['kpi_code'] for k in b['kras'] for p in k['kpis'] if p['cumulative'] == cumulative and p['auto_rating'] == auto)


def steps(page: Page) -> Locator:
    return page.get_by_role('list', name='Các bước Mid-Year').get_by_role('listitem')


@pytest.mark.ts('TS-36.1')
def test_kpi_tags_sit_in_the_head_of_the_kpi_frame_next_to_the_chevron(page: Page, login):
    scenario('S-MY2026')
    login('EMP-022', '/my-review')
    d = open_kpi(page, pick('GS-2026-022', 'EMP-022', 'Y', 'Y'))                  # e.g. COM-03 Professional Development Hours
    head = kpi_head(d)
    tags = head.get_by_test_id('kpi-tag')
    expect(tags).to_have_count(2)
    expect(tags.nth(0)).to_have_text('Cộng dồn trong năm')
    expect(tags.nth(1)).to_have_text('Automation')
    # measured in one go inside the page: the drawer is still sliding in, boxes read one by one would be from different frames
    r = head.evaluate('''h => {
      const t = [...h.querySelectorAll('[data-testid=kpi-tag]')].pop().getBoundingClientRect()
      const c = [...h.querySelectorAll('svg')].pop().getBoundingClientRect(), b = h.getBoundingClientRect()
      return { left: t.left - (b.left + b.width / 2), gap: c.left - t.right, mid: Math.abs((t.top + t.bottom) / 2 - (c.top + c.bottom) / 2) }
    }''')
    assert r['left'] > 0                                                              # on the right of the head line
    assert 0 <= r['gap'] <= 24                                                        # right next to the open / close mark
    assert r['mid'] <= 4                                                              # on the same line
    assert tags.nth(0).evaluate('e => getComputedStyle(e).color') == INDIGO          # a colour of the palette, not grey
    expect(d.get_by_text('Cộng dồn trong năm', exact=True)).to_have_count(1)          # the old row in the body is gone
    expect(d.get_by_text('Automation', exact=True)).to_have_count(1)
    head.click()                                                                      # closed, the frame still says what kind of KPI
    expect(head).to_have_attribute('aria-expanded', 'false')
    expect(tags).to_have_count(2)
    d.get_by_role('button', name='Hủy').click()
    d = open_kpi(page, pick('GS-2026-022', 'EMP-022', 'N', 'N'))                    # a Manual KPI: one tag, no "Cộng dồn"
    expect(kpi_head(d).get_by_test_id('kpi-tag')).to_have_count(1)
    expect(kpi_head(d).get_by_test_id('kpi-tag')).to_have_text('Manual')


@pytest.mark.ts('TS-36.1')
def test_steps_are_the_first_frame_and_show_where_the_review_stands(page: Page, login):
    scenario('S-MY2026')                                                              # 01/07/2026: EMP-022 has not rated yet
    login('EMP-022', '/my-review')
    frame = page.get_by_role('region', name='Tiến trình Mid-Year')
    expect(frame).to_be_visible()
    card = page.get_by_role('region', name='Tiến độ đánh giá')
    assert frame.bounding_box()['y'] < card.bounding_box()['y']                       # first frame of the block, above the progress row
    # only the notice bar of the deadlines (it can be closed) stands above it (decision 0032 E2; test_inc6_cr029b_ui.py)
    assert frame.bounding_box()['y'] > page.get_by_text('Hạn đánh giá Mid-Year').bounding_box()['y']
    assert frame.bounding_box()['width'] >= card.locator('xpath=..').bounding_box()['width'] - 2   # the whole width of the block
    s = steps(page)
    expect(s).to_have_count(3)
    expect(s.nth(0)).to_have_attribute('aria-current', 'step')
    expect(s.nth(0)).to_have_attribute('data-state', 'current')
    expect(s.nth(0)).to_contain_text('Đang chờ')
    for i in (1, 2):
        expect(s.nth(i)).to_have_attribute('data-state', 'upcoming')
        expect(s.nth(i)).to_contain_text('Chưa tới')
    expect(s.nth(2)).to_contain_text('Đóng 31/07/2026')
    node = s.nth(0).get_by_test_id('step-node')
    assert node.evaluate('e => getComputedStyle(e).backgroundColor') == ROSE          # the step waiting now is Rose (selected)
    assert node.bounding_box()['width'] >= 32                                         # bigger than the old 24 px mark
    draft('GS-2026-022', 'EMP-022', 'Employee', submit=True)                          # the employee submits
    page.reload()
    expect(s.nth(0)).to_have_attribute('data-state', 'done')
    expect(s.nth(0)).to_contain_text('Xong')
    expect(s.nth(0)).to_contain_text(re.compile(r'Đã Submit \d\d/\d\d/2026'))
    expect(s.nth(1)).to_have_attribute('aria-current', 'step')
    expect(s.nth(1)).to_contain_text('Đang chờ')
    expect(s.nth(0).get_by_test_id('step-line')).to_have_attribute('data-filled', 'true')    # the line after a done step is filled
    expect(s.nth(1).get_by_test_id('step-line')).to_have_attribute('data-filled', 'false')


@pytest.mark.ts('TS-31.1')
def test_steps_after_mid_year_closed_with_a_side_not_submitted(page: Page, login):
    scenario('S-TS31')                                                                # 01/08/2026: EMP-038 did not submit
    login('EMP-038', '/my-review')
    s = steps(page)
    expect(s.nth(0)).to_have_attribute('data-state', 'missed')
    expect(s.nth(0)).to_contain_text('Chưa Submit')
    expect(s.nth(2)).to_have_attribute('data-state', 'done')
    expect(s.nth(2)).to_contain_text('Đã đóng 31/07/2026')
    expect(page.locator('[aria-current=step]')).to_have_count(0)                     # closed: no step is waiting any more
