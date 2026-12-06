"""CR-008 E2E (reviewer CR008_1 finding 8): the shared FilterBar on 7.2 as Campus HR and L1 see it (DR-37), and the
collapsed left menu (standard section 5: remembered after reload, keyboard Enter / Esc on a group's panel)."""
import pytest
from conftest import api
from playwright.sync_api import Page, expect

CAHR_C01 = 'EMP-027'         # Campus HR C01: sees people who left (DR-37)
L1_C01 = 'EMP-020'           # L1 C01: Active people only
CHR_DIRECTOR = 'EMP-003'     # Corporate HR: menu groups 1, 2, 3, 4, 7, 8
PANEL = '[data-slot="popover-content"]'


@pytest.mark.req('DR-37', 'PM-02')
def test_directory_filter_bar_follows_the_role(page: Page, login):
    tok = login(CAHR_C01, '/org/directory')
    n = len(api('/api/employees', token=tok)['rows'])                     # default: Active only
    expect(page.get_by_role('heading', name='Employee Directory').locator('..')).to_contain_text(f'{n} nhân viên')
    page.get_by_role('button', name='Bộ lọc').click()
    panel = page.locator(PANEL)
    expect(panel.get_by_role('combobox')).to_have_count(5)                 # đơn vị, department, designation, category, trạng thái
    expect(panel.locator('select')).to_have_count(0)                       # shared Select, no native select (CR-010)
    panel.get_by_label('Trạng thái').click()
    page.get_by_role('option', name='Tất cả').click()
    page.keyboard.press('Escape')
    chip = page.get_by_title('Bỏ lọc Trạng thái')
    expect(chip).to_contain_text('Trạng thái: Tất cả')
    expect(page.get_by_label('1 bộ lọc đang bật')).to_be_visible()
    page.get_by_role('button', name='Xóa bộ lọc').click()
    expect(chip).to_have_count(0)
    expect(page.get_by_role('heading', name='Employee Directory').locator('..')).to_contain_text(f'{n} nhân viên')

    login(L1_C01, '/org/directory')
    page.get_by_role('button', name='Bộ lọc').click()
    expect(page.locator(PANEL).get_by_role('combobox')).to_have_count(4)  # no Trạng thái: L1 never sees people who left
    expect(page.locator(PANEL).get_by_label('Trạng thái')).to_have_count(0)


def test_collapsed_menu_is_remembered_and_works_with_the_keyboard(page: Page, login):
    login(CHR_DIRECTOR, '/org/directory')
    menu = page.locator('nav').first
    menu.get_by_role('button', name='Thu gọn menu').click()
    page.reload()
    page.wait_for_load_state('networkidle')
    expect(menu.get_by_role('button', name='Mở rộng menu')).to_be_visible()
    assert round(menu.bounding_box()['width']) == 72
    expect(menu.get_by_role('button', name='7. Organization')).to_have_attribute('aria-current', 'true')

    group = menu.get_by_role('button', name='8. Configuration')
    group.focus()
    page.keyboard.press('Enter')
    expect(page.locator(PANEL).get_by_role('link')).to_have_count(4)
    page.keyboard.press('Escape')
    expect(page.locator(PANEL)).to_have_count(0)
    expect(group).to_be_focused()
