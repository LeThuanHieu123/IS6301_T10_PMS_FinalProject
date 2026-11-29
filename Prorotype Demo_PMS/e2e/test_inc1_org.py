"""INC-1 E2E (plan section 8, rule 5; written with CR-002, decision 0009 C5): main path of each INC-1 TS with the accounts of the TS,
plus the 7.1 screen of CR-002 (two views, layouts, breadcrumb, search, direct report count) and CR-003 (no menu 1.2), and the
PM-02 scope as a Campus HR sees it (reviewer G4.1 on CR-002, findings 1, 2, 6). Other branches are API tests in backend/tests."""
import re

import pytest
from conftest import WEB, api, token
from playwright.sync_api import Page, expect

CHR_C02 = 'EMP-007'          # Corporate HR, campus phụ trách C02 (TS-16.1)
CHR_DIRECTOR = 'EMP-003'     # Director HR
CAHR_C01 = 'EMP-027'         # Campus HR C01 (Quách Thị Phương)
SEARCH = 'Tìm theo tên hoặc mã nhân viên'
VACANT = 'Vị trí trống · Backup đang làm thay: Phạm Văn Toàn (EMP-036)'


def find_person(page: Page, code: str) -> None:
    page.get_by_placeholder(SEARCH).fill(code)
    page.get_by_role('button', name=re.compile(code)).click()
    page.wait_for_load_state('networkidle')


def card(page: Page, key: str):
    return page.locator(f'[data-node="{key}"]')


def below(page: Page, key: str):
    """The branch drawn under a card (TreeLayout: the card's parent holds the card and its children)."""
    return page.locator(f'[data-node^="{key}"]').locator('xpath=..')


@pytest.mark.ts('TS-16.1')
def test_ts16_chr_of_c02_sees_c04_and_people_without_account_cannot_log_in(page: Page, login, demo_password):
    login(CHR_C02, '/org/structure')
    card(page, 'C04').get_by_text('Org chart cả đơn vị').click()
    expect(page.get_by_label('Breadcrumb')).to_contain_text('Campus TP.HCM - Thủ Đức')
    expect(card(page, 'EMP-055')).to_contain_text('Tạ Bảo Ngọc')                 # Principal C04
    expect(card(page, 'EMP-055')).to_contain_text('6 direct report')

    rows = api('/api/employees?has_account=false', token=token(CHR_C02))['rows']
    page.evaluate('() => sessionStorage.clear()')
    page.goto(WEB + '/')
    page.locator('#u').fill(rows[0]['work_email'])
    page.locator('#p').fill(demo_password)
    page.get_by_role('button', name='Đăng nhập').click()
    expect(page.get_by_text('Tài khoản không tồn tại')).to_be_visible()


@pytest.mark.ts('TS-33.1')
@pytest.mark.req('DR-38')
def test_ts33_vacant_l1_position_with_backup_then_new_coordinator(page: Page, login):
    login(CHR_C02, '/demo/hrms')
    page.get_by_role('button', name='Chạy', disabled=False).first.click()        # "EMP-037 nghỉ việc"
    expect(page.get_by_text('Đã chạy').first).to_be_visible()

    page.goto(WEB + '/config/access')
    page.get_by_placeholder(re.compile('Tìm username')).fill('EMP-037')
    expect(page.get_by_role('row', name=re.compile('EMP-037'))).to_contain_text('Locked')

    page.goto(WEB + '/org/structure')
    find_person(page, 'EMP-038')
    vacancy = page.locator('[data-node^="vacancy-"]')
    expect(vacancy).to_contain_text('Vị trí trống')
    expect(vacancy).to_contain_text('Backup đang làm thay: Phạm Văn Toàn (EMP-036)')
    expect(vacancy).to_contain_text('3 direct report')
    for code in ('EMP-038', 'EMP-039', 'EMP-040'):                              # the 3 teachers stay under the box
        expect(below(page, 'vacancy-').locator(f'[data-node="{code}"]')).to_have_count(1)
    expect(card(page, 'EMP-037')).to_have_count(0)
    vacancy.get_by_role('button').first.click()
    expect(page.get_by_role('dialog')).to_contain_text('Phạm Văn Toàn (EMP-036)')
    page.keyboard.press('Escape')
    card(page, 'EMP-038').get_by_role('button').first.click()                   # panel of one teacher (DR-38, panel side)
    expect(page.get_by_role('dialog')).to_contain_text('Phan Trọng Nghĩa (EMP-039)')       # backup as in HRMS
    expect(page.get_by_role('dialog')).to_contain_text(VACANT)                              # Reports To: the vacant box
    page.keyboard.press('Escape')

    page.goto(WEB + '/demo/hrms')
    page.get_by_role('button', name='Chạy', disabled=False).first.click()        # "Coordinator mới thay EMP-037"
    page.wait_for_load_state('networkidle')
    page.goto(WEB + '/org/structure')
    find_person(page, 'EMP-038')
    expect(card(page, 'EMP-073')).to_contain_text('Mai Đức Khang')
    expect(card(page, 'EMP-073')).to_contain_text('3 direct report')
    for code in ('EMP-038', 'EMP-039', 'EMP-040'):
        expect(below(page, 'EMP-073').locator(f'[data-node="{code}"]')).to_have_count(1)
    expect(page.locator('[data-node^="vacancy-"]')).to_have_count(0)


@pytest.mark.req('DR-01')
def test_cr002_views_layout_breadcrumb_and_cr003_no_menu_1_2(page: Page, login):
    login(CHR_DIRECTOR, '/org/structure')
    expect(page.get_by_role('navigation').first).not_to_contain_text('Báo cáo D1 - D10')     # CR-003
    page.get_by_label('Mở Campus Hà Nội').click()
    page.locator('[data-node^="C01/"]').filter(has_text='Campus Academic').get_by_text('Show details').click()   # DR-01
    expect(page.get_by_label('Breadcrumb')).to_contain_text('Campus Hà Nội')
    expect(page.get_by_label('Breadcrumb')).to_contain_text('Campus Academic')
    expect(card(page, 'EMP-020')).to_contain_text('Lâm Thị Thu')

    page.get_by_label('Xếp dọc').click()
    page.reload()
    page.wait_for_load_state('networkidle')
    assert page.evaluate('() => localStorage.getItem("pms.orgLayout")') == 'vertical'     # layout remembered

    page.get_by_placeholder(SEARCH).fill('ta bao ngoc')                                    # no accents needed
    expect(page.get_by_role('button', name=re.compile('EMP-055'))).to_be_visible()
    find_person(page, 'EMP-018')                                    # C01 › School Leadership & Administration
    expect(page.get_by_label('Breadcrumb')).to_contain_text('School Leadership & Administration')
    expect(card(page, 'EMP-017')).to_contain_text('7 direct report')        # whole-group count, 2 of them drawn here
    page.get_by_label('Breadcrumb').get_by_role('button', name='Campus Hà Nội').click()
    expect(card(page, 'EMP-017')).to_contain_text('Đinh Thị Kim')                # whole unit: Principal C01
    page.get_by_label('Breadcrumb').get_by_role('button', name='Organization Chart').click()
    expect(card(page, 'C01')).to_be_visible()


@pytest.mark.req('PM-02', 'DR-01')
def test_campus_hr_opens_only_own_campus_and_searches_only_inside_it(page: Page, login):
    login(CAHR_C01, '/org/structure')
    expect(card(page, 'C01').get_by_text('Org chart cả đơn vị')).to_be_visible()
    expect(card(page, 'C04').get_by_text('Org chart cả đơn vị')).to_have_count(0)
    page.get_by_label('Mở Campus TP.HCM - Thủ Đức').click()
    expect(page.locator('[data-node^="C04/"]').first).to_be_visible()
    expect(page.locator('[data-node^="C04/"]').get_by_text('Show details')).to_have_count(0)
    page.get_by_placeholder(SEARCH).fill('EMP-055')                                        # Principal C04
    expect(page.get_by_text('Không tìm thấy trong phạm vi của bạn')).to_be_visible()
    page.get_by_placeholder(SEARCH).fill('EMP-017')                                        # Principal C01
    expect(page.get_by_role('button', name=re.compile('EMP-017'))).to_be_visible()
