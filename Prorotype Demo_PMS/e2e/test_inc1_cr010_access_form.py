"""CR-010 E2E: Campus HR in menu 8.3 (DR-46, PM-03 Campus HR C R U / campus) and the account drawer built on the form
standard (06_UI_Standard section 9: every field is a field, one choice = Combobox, several = MultiSelect). CR-013: row
actions in the ⋮ menu, forms in a drawer."""
import re

import pytest
from conftest import menu
from playwright.sync_api import Page, expect

CAHR_C01 = 'EMP-027'         # Quách Thị Phương, Campus HR C01
CHR = 'EMP-003'              # Director HR, Corporate HR


@pytest.mark.br('DR-46')
@pytest.mark.req('PM-03')
def test_campus_hr_manages_c01_accounts_but_leaves_the_principal_to_corporate_hr(page: Page, login):
    login(CAHR_C01, '/config/access')
    expect(page.get_by_role('heading', name='Access Management')).to_be_visible()
    expect(page.get_by_text('Tài khoản PMS của C01')).to_be_visible()
    expect(page.get_by_text('tuan.lm.003')).to_have_count(0)                     # HQ accounts are outside his campus
    search = page.get_by_placeholder(re.compile('Tìm username'))
    search.fill('kim.dt.017')
    m = menu(page, 'kim.dt.017')
    expect(m).to_contain_text('Nhân sự cấp cao: chỉ Corporate HR khóa, mở khóa, sửa role')
    expect(m.get_by_role('menuitem')).to_have_count(0)
    page.keyboard.press('Escape')
    search.fill('quan.cm.022')
    menu(page, 'quan.cm.022', 'Khóa')
    expect(page.get_by_text('Đã khóa quan.cm.022@growthgroup.demo')).to_be_visible()
    expect(menu(page, 'quan.cm.022').get_by_role('menuitem', name='Mở khóa')).to_be_visible()
    page.keyboard.press('Escape')

    page.get_by_role('button', name='Tạo tài khoản').click()
    dialog = page.get_by_role('dialog')
    expect(dialog.locator('select')).to_have_count(0)                             # no native select (the bug of 19/11)
    expect(dialog.locator('#ad-username')).to_be_disabled()
    expect(dialog.locator('#ad-username')).to_have_attribute('placeholder', 'Tự sinh sau khi lưu')
    dialog.locator('#ad-roles').click()
    expect(page.get_by_role('checkbox', name='Corporate HR')).to_be_disabled()   # only Corporate HR gives it
    expect(page.get_by_text('Chỉ Corporate HR gán role này')).to_be_visible()
    page.keyboard.press('Escape')
    dialog.locator('#ad-emp').click()
    expect(page.get_by_text('Không có nhân viên nào chưa có tài khoản')).to_be_visible()   # every C01 employee has one


@pytest.mark.req('PM-03')
def test_corporate_hr_picks_the_employee_by_search(page: Page, login):
    login(CHR, '/config/access')
    page.get_by_role('button', name='Tạo tài khoản').click()
    dialog = page.get_by_role('dialog')
    dialog.locator('#ad-emp').click()
    page.get_by_role('textbox', name='Tìm mã, tên, chức danh').fill('emp-042')
    page.keyboard.press('Enter')
    expect(dialog.locator('#ad-emp')).to_contain_text('EMP-042')
    dialog.locator('#ad-roles').click()
    page.get_by_role('checkbox', name='Corporate HR').click()
    page.keyboard.press('Escape')
    dialog.locator('#ad-campuses').click()
    page.get_by_role('checkbox', name='C02').click()
    page.keyboard.press('Escape')
    expect(dialog.locator('#ad-campuses')).to_contain_text('C02')
    expect(dialog.get_by_role('button', name='Tạo tài khoản')).to_be_enabled()
