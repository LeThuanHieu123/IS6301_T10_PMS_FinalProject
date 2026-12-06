"""CR-034 E2E (decision 0036 B2 - B4, B5, B8, B10 - B13): menu 4 for Corporate HR EMP-004, and one popup of menu 3.
- the tab "Bảng chuẩn hóa" carries an amber chip with a warning sign and no number; once the campus is published there
  is no chip, no warning bar and no amber card, and the tab Cài đặt of that cycle is read only (Sửa off, why);
- every popup has the frame of a drawer head: title 18 px semibold, X in the corner, a line under the head and a line
  above the buttons (the Publish box of menu 4, the rubric of menu 3);
- the drawer Áp mức keeps Hủy / Áp mức at its bottom while its body scrolls, and its preview counts the levels off;
- the people table has "Thiếu Self Rating" (Có / Không) instead of "Cờ"; menu 4 never says "N người";
- the bell curve draws its lines again (animation), not when the computer asks for reduced motion."""
import re

import pytest
from playwright.sync_api import Locator, Page, expect
from test_inc6_midyear import scenario

KEEP = 'Điểm campus sát bell curve chuẩn, giữ nguyên'


def _frame(box: Locator) -> None:
    """Head of the popup like a drawer head (B5): big title, X, a line under the head; a line above the buttons."""
    title = box.locator('[data-slot=dialog-title]')
    assert title.evaluate('e => [getComputedStyle(e).fontSize, getComputedStyle(e).fontWeight]') == ['18px', '600']
    expect(box.get_by_role('button', name='Đóng', exact=True).first).to_be_visible()
    head = box.locator('[data-slot=dialog-header]')
    assert head.evaluate('e => getComputedStyle(e).borderBottomWidth') == '1px'
    foot = box.locator('[data-slot=dialog-footer]')
    if foot.count():
        assert foot.evaluate('e => getComputedStyle(e).borderTopWidth') == '1px'


def _people_text(page: Page) -> str:
    return page.locator('main').inner_text().replace('Người làm', '')        # column "Người làm" = the account (kept, D)


@pytest.mark.br('BR-27.1', 'BR-27.3', 'BR-24.2')
@pytest.mark.req('PM-34', 'PM-36')
def test_tab_chip_without_number_then_nothing_amber_and_settings_read_only_after_publish(page: Page, login):
    scenario('S-YELATE2026')                                                    # 16/12/2026: every campus in Normalization
    login('EMP-004', '/normalization')
    main = page.locator('main')
    tab = main.get_by_role('tab', name=re.compile('^Bảng chuẩn hóa'))
    expect(tab.get_by_role('img', name='Có mức lệch guideline')).to_be_visible()
    assert not re.search(r'\d', tab.inner_text()), tab.inner_text()             # no number in the tab (B2)
    expect(main.get_by_role('status').filter(has_text='mức lệch guideline')).to_be_visible()
    head = main.get_by_role('table', name='Nhân viên trong campus').locator('thead')
    expect(head).to_contain_text('Thiếu Self Rating')
    expect(head.get_by_text('Cờ', exact=True)).to_have_count(0)
    values = main.get_by_role('table', name='Nhân viên trong campus').locator('tbody tr').evaluate_all(
        'rs => rs.map(r => [...r.querySelectorAll("th, td")].map(c => c.innerText.trim()))')
    idx = head.locator('th').evaluate_all('hs => hs.map(h => h.innerText.trim())').index('Thiếu Self Rating')
    assert {v[idx] for v in values} <= {'Có', 'Không'}, {v[idx] for v in values}
    assert not re.search(r'người', _people_text(page)), 'menu 4 still says "người"'
    main.get_by_role('tab', name='Cài đặt chuẩn hóa').click()
    expect(main).to_contain_text('Mức lệch cho phép')
    expect(main).to_contain_text(re.compile(r'Vd 3A chuẩn 23% ± 5%: từ 18% đến 28% là đạt'))
    assert not re.search(r'người', _people_text(page))
    expect(main.get_by_role('button', name='Sửa')).to_be_enabled()
    main.get_by_role('tab', name=re.compile('^Bảng chuẩn hóa')).click()

    page.get_by_role('button', name='Publish').click()
    box = page.get_by_role('dialog')
    _frame(box)
    box.get_by_label('Lý do giữ nguyên điểm').fill(KEEP)
    box.get_by_role('button', name='Publish').click()
    expect(page.get_by_text('Đã publish campus C01 (19 nhân viên)')).to_be_visible()
    expect(tab.get_by_role('img', name='Có mức lệch guideline')).to_have_count(0)              # B3
    expect(main.get_by_role('status').filter(has_text='mức lệch guideline')).to_have_count(0)
    cards = page.get_by_role('group', name='Lọc nhân viên theo mức').get_by_role('button')
    expect(cards.first).to_contain_text('Lệch')
    assert cards.evaluate_all('bs => bs.filter(b => getComputedStyle(b).borderTopWidth === "2px").length') == 0
    main.get_by_role('tab', name='Cài đặt chuẩn hóa').click()
    expect(main.get_by_role('button', name='Sửa')).to_be_disabled()
    expect(main).to_contain_text('Chu kỳ đã publish: cài đặt chỉ xem (bản lưu lúc publish 16/12/2026)')
    frame = main.get_by_role('button', name='Danh mục mức chuẩn hóa · 7 mức (cố định)')
    expect(frame).to_have_attribute('aria-expanded', 'false')                                  # closed at first (B6)
    frame.click()
    expect(page.get_by_role('table', name='Danh mục mức chuẩn hóa').locator('thead')).to_contain_text('Điều chỉnh')


@pytest.mark.br('BR-28.1', 'BR-24.2')
@pytest.mark.req('PM-33')
def test_level_drawer_buttons_stay_at_the_bottom_and_the_preview_counts_levels_off(page: Page, login):
    scenario('S-YELATE2026')
    page.set_viewport_size({'width': 1440, 'height': 640})                    # short screen: the body has to scroll
    login('EMP-004', '/normalization')
    page.get_by_role('button', name='Áp mức cho campus').click()
    drawer = page.get_by_role('dialog', name='Áp mức cho campus C01')
    preview = drawer.get_by_role('region', name='Xem trước')
    expect(preview.get_by_role('heading', name='Xem trước', exact=True)).to_be_visible()
    expect(preview).not_to_contain_text('chưa lưu')
    expect(preview).to_contain_text(re.compile(r'\d+ / 19 nhân viên đổi rating'))
    expect(preview).to_contain_text('Mức lệch guideline: 5 → 4')
    table = preview.get_by_role('table', name='Các mức lệch guideline khi áp mức này')
    expect(table.locator('tbody tr').filter(has_text='2B')).to_contain_text('Đạt')            # off before, fine after
    expect(table.locator('tbody tr').filter(has_text='4B')).to_contain_text('nhân viên')
    actions = drawer.locator('[data-slot=form-actions]')
    for where in ('0', 'el.scrollHeight'):
        drawer.locator('[data-slot=form-actions]').evaluate(f'b => {{ const el = b.closest(".overflow-y-auto"); el.scrollTop = {where} }}')
        gap = actions.evaluate('b => b.closest("[data-slot=sheet-content]").getBoundingClientRect().bottom - b.getBoundingClientRect().bottom')
        assert abs(gap) <= 1, gap                                                # the buttons sit on the bottom edge
    expect(actions.get_by_role('button', name='Áp mức')).to_be_visible()


@pytest.mark.br('BR-27.1')
def test_bell_curve_draws_its_lines_unless_reduced_motion(page: Page, login):
    scenario('S-YELATE2026')
    login('EMP-004', '/normalization')
    curve = page.get_by_role('region', name='Bell curve của campus')
    expect(curve).to_have_attribute('data-draw-ms', '900')                     # the lines animate again (B10)
    expect(curve.locator('.recharts-line-curve')).to_have_count(3)
    page.wait_for_timeout(1000)                                                 # wait for the drawing to end
    expect(curve.locator('.recharts-line-dots')).to_have_count(3)
    page.emulate_media(reduced_motion='reduce')
    page.reload()
    expect(page.get_by_role('region', name='Bell curve của campus')).to_have_attribute('data-draw-ms', '0')


def test_a_popup_of_menu_3_has_the_same_frame(page: Page, login):
    scenario('S-GOAL2026')
    login('EMP-022', '/goal-setting/GS-2026-022')
    page.get_by_role('table', name='KRA của goal sheet').locator('button[aria-expanded="false"]').first.click()
    page.get_by_role('button', name=re.compile('^Xem rubric của ')).first.click()
    box = page.get_by_role('dialog', name=re.compile('^Rubric của '))
    _frame(box)
    assert box.locator('[data-slot=dialog-body]').count() == 1
