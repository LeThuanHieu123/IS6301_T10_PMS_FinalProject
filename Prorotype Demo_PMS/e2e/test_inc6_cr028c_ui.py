"""CR-028 vòng 3 E2E (decision 0031 F1 - F4), the last UI notes on the Mid-Year screen of menu 6 and of the L1 (menu 5):
the tabs KPI / Tổng kết are the secondary tab row of menu 3 (F1); the switch Mid-Year / Year-End and every segmented switch
of the app share one bigger size (F2); Comment and Submit sit in the row of the page title, the card "Tiến độ đánh giá"
takes the whole block (F3); "Xem hạn" is an icon button right of the switch, its words only on hover / focus (F4).
Only what the page shows; positions are measured inside the page in one go."""
import re

import pytest
from conftest import token
from playwright.sync_api import Page, expect
from test_inc6_midyear import call, scenario

ROSE, CLEAR = 'rgb(190, 24, 93)', 'rgba(0, 0, 0, 0)'
SWITCH = '[role=tablist][aria-label="Giai đoạn đánh giá"]'

# boxes of the title, the buttons in the title row, the phase switch, the card and the Mid-Year block, read in one go
LAYOUT = '''() => {
  const box = (e) => {
    if (!e) return null
    const r = e.getBoundingClientRect()
    return { top: r.top, bottom: r.bottom, left: r.left, right: r.right, width: r.width, height: r.height }
  }
  const head = document.querySelector('main h1')
  return {
    h1: box(head),
    buttons: [...document.querySelectorAll('[data-slot=header-actions] > button')].map((b) => ({ text: b.textContent, ...box(b) })),
    switch: box(document.querySelector('[role=tablist][aria-label="Giai đoạn đánh giá"]')),
    card: box(document.querySelector('section[aria-label="Tiến độ đánh giá"]')),
    block: box(document.querySelector('[data-slot=tabs-content][data-state=active]')),
    page: { scroll: document.documentElement.scrollWidth, inner: window.innerWidth },
  }
}'''


def mid(b: dict) -> float:
    return (b['top'] + b['bottom']) / 2


@pytest.mark.ts('TS-36.1')
def test_kpi_and_summary_tabs_are_the_secondary_tab_row_of_menu_3(page: Page, login):
    scenario('S-MY2026')
    login('EMP-004', '/goal-setting')                                                    # menu 3: Tất cả / Academic / Non-Academic
    model = page.get_by_role('tablist', name='Nhóm chức danh').locator('[aria-selected=true]')
    model.wait_for()
    model_class = model.get_attribute('class')
    login('EMP-022', '/my-review')
    n = call('GET', '/api/goal-sheets/GS-2026-022/mid-year', token('EMP-022'))['counts']['kpis']
    row = page.get_by_role('tablist', name='Nội dung Mid-Year')
    kpi, summary = row.get_by_role('tab', name=re.compile('^KPI')), row.get_by_role('tab', name=re.compile('^Tổng kết'))
    expect(kpi).to_have_attribute('aria-selected', 'true')
    expect(kpi).to_have_text(f'KPI{n}')                                                  # the name, then the count in a badge
    assert kpi.get_attribute('class') == model_class                                     # the very same tab as menu 3 (StatusTabs)
    s = row.evaluate('''r => {
      const on = r.querySelector('[aria-selected=true]'), c = getComputedStyle(on), rs = getComputedStyle(r)
      const badge = getComputedStyle(on.querySelector('span'))
      return { line: c.borderBottomWidth, lineColor: c.borderBottomColor, color: c.color, bg: c.backgroundColor,
               rowLine: rs.borderBottomWidth, rowStyle: rs.borderBottomStyle, badge: badge.borderRadius, badgeColor: badge.color }
    }''')
    assert (s['line'], s['lineColor'], s['color']) == ('2px', ROSE, ROSE)               # Rose underline under the chosen tab
    assert s['bg'] == CLEAR                                                              # no rounded pill any more
    assert (s['rowLine'], s['rowStyle']) == ('1px', 'solid')                             # one line under the whole row
    assert s['badge'] != '0px' and s['badgeColor'] == ROSE                               # round badge, Rose in the chosen tab
    summary.click()
    expect(summary).to_have_attribute('aria-selected', 'true')
    expect(kpi).to_have_attribute('aria-selected', 'false')
    expect(page.get_by_role('tabpanel', name='Tổng kết')).to_contain_text('Thành tích nổi bật')


@pytest.mark.ts('TS-36.1')
def test_segmented_switches_share_one_bigger_size(page: Page, login):
    scenario('S-MY2026')
    login('EMP-022', '/my-review')
    page.locator(SWITCH).wait_for()
    me = page.locator(SWITCH).evaluate('''t => { const on = t.querySelector('[aria-selected=true]'), c = getComputedStyle(on)
      return { h: t.getBoundingClientRect().height, font: c.fontSize, weight: c.fontWeight, color: c.color, pad: c.paddingLeft } }''')
    assert me['h'] == 44 and me['font'] == '16px' and me['pad'] == '16px'               # was 36 px high, 14 px text, 12 px padding
    assert me['weight'] == '600' and me['color'] == ROSE                                 # the chosen phase stands out
    login('EMP-007', '/org/structure')                                                   # 7.1: the two button groups of the view
    groups = page.get_by_role('group', name=re.compile('^(Chế độ xem|Hướng sơ đồ)$'))
    expect(groups).to_have_count(2)
    for g in (groups.nth(0), groups.nth(1)):
        o = g.evaluate('''t => { const on = t.querySelector('[aria-pressed=true]'), c = getComputedStyle(on)
          return { h: t.getBoundingClientRect().height, font: c.fontSize, pad: c.paddingLeft, color: c.color } }''')
        assert o == {'h': 44, 'font': '16px', 'pad': '16px', 'color': ROSE}


@pytest.mark.ts('TS-36.1')
@pytest.mark.parametrize('who,path,title,submit', [
    ('EMP-022', '/my-review', 'My Appraisal Rating & Review', 'Submit tự đánh giá'),
    ('EMP-020', '/team-review/GS-2026-022', 'Đánh giá: ', 'Submit đánh giá Mid-Year'),
])
def test_comment_and_submit_sit_in_the_title_row(page: Page, login, who, path, title, submit):
    scenario('S-MY2026')
    login(who, path)
    expect(page.get_by_role('heading', level=1)).to_contain_text(title)
    expect(page.get_by_role('button', name=submit, exact=True)).to_be_visible()
    for width in (1440, 1280):
        page.set_viewport_size({'width': width, 'height': 900})
        r = page.evaluate(LAYOUT)
        assert [b['text'].startswith(t) for b, t in zip(r['buttons'], ('Comment', submit), strict=True)] == [True, True]
        for b in r['buttons']:
            assert b['left'] >= r['h1']['right']                                         # right of the title
            assert abs(mid(b) - mid(r['h1'])) <= 4                                       # on the title line
        assert r['buttons'][-1]['right'] <= r['page']['inner']
        if r['card']:                                                                    # the side being rated: the card spans the block
            assert abs(r['card']['width'] - r['block']['width']) <= 1
        assert r['page']['scroll'] <= r['page']['inner']                                 # no sideways scroll
    block = page.locator('[data-slot=tabs-content][data-state=active]')
    expect(block.get_by_role('button', name=re.compile('^Comment'))).to_have_count(0)    # no longer next to the card
    expect(block.get_by_role('button', name=submit)).to_have_count(0)
    page.set_viewport_size({'width': 375, 'height': 812})                                # phone: the buttons go under the title
    r = page.evaluate(LAYOUT)
    assert r['page']['scroll'] <= r['page']['inner']
    assert all(b['top'] >= r['h1']['bottom'] and b['right'] <= r['page']['inner'] for b in r['buttons'])
    page.set_viewport_size({'width': 1440, 'height': 900})
    page.get_by_role('tab', name='Year-End').click()                                     # they belong to Mid-Year only
    expect(page.get_by_role('button', name=re.compile('^Comment'))).to_have_count(0)


@pytest.mark.ts('TS-36.1')
def test_xem_han_is_an_icon_button_right_of_the_phase_switch(page: Page, login):
    scenario('S-MY2026')
    login('EMP-022', '/my-review')
    bar = page.get_by_role('status').filter(has_text='Hạn đánh giá Mid-Year')
    btn = page.get_by_role('button', name='Xem hạn Mid-Year')
    expect(bar).to_be_visible()
    expect(btn).to_have_count(0)                                                         # the bar shows: nothing to open again
    bar.get_by_role('button', name='Đóng').click()
    expect(btn).to_have_attribute('aria-label', 'Xem hạn Mid-Year')
    expect(btn).to_have_text('')                                                         # only the icon, no words
    r = page.evaluate('''() => {
      const s = document.querySelector('[role=tablist][aria-label="Giai đoạn đánh giá"]').getBoundingClientRect()
      const b = document.querySelector('button[aria-label="Xem hạn Mid-Year"]').getBoundingClientRect()
      return { gap: b.left - s.right, mid: Math.abs((b.top + b.bottom) / 2 - (s.top + s.bottom) / 2), h: b.height, w: b.width, sh: s.height }
    }''')
    assert 0 <= r['gap'] <= 12 and r['mid'] <= 1                                        # right next to the switch, same line
    assert r['h'] == r['sh'] == 44 and r['w'] == 44
    tip = page.get_by_role('tooltip')
    btn.hover()                                                                          # the words show on hover …
    expect(tip).to_have_text('Xem hạn Mid-Year')
    page.mouse.move(700, 600, steps=5)                                                   # away: the words go
    expect(tip).to_have_count(0)
    btn.focus()                                                                          # … and on keyboard focus
    expect(tip).to_have_text('Xem hạn Mid-Year')
    btn.click()                                                                          # same job as before: the bar comes back
    expect(bar).to_be_visible()
    expect(btn).to_have_count(0)
