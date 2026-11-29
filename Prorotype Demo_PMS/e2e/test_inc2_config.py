"""INC-2 E2E (plan section 8, rule 5): main path of each INC-2 TS with the accounts of the TS, on menus 8.1, 8.2, 8.4.
Other branches are API tests in backend/tests/test_inc2_*.py. States after the cycles are opened come from scenario
S-CYC2026 (real service calls) and the demo clock, never from writes into the database. CR-013: create / clone / edit
open a drawer; row and header actions sit in the ⋮ menu."""
import re

import pytest
from conftest import api, menu, token
from playwright.sync_api import Page, expect

CHR = 'EMP-011'           # Corporate HR of TS-21.4, TS-23.1, TS-30.1
CAHR_C01 = 'EMP-027'      # Campus HR C01 of TS-21.1, TS-21.2


def open_2026_and_go(day: str | None = None) -> None:
    """Scenario S-CYC2026 (5 cycles 2026 Active on 02/01/2026), then the demo clock to `day`."""
    tok = token(CHR)
    api('/api/demo/scenarios/S-CYC2026', {}, tok)
    if day:
        api('/api/demo/clock', {'date': day}, token(CHR))


def save_policy(page: Page) -> None:
    page.get_by_role('button', name='Lưu policy').click()
    page.wait_for_load_state('networkidle')


@pytest.mark.ts('TS-21.1')
def test_ts21_1_campus_hr_clones_2025_and_activates(page: Page, login):
    login(CAHR_C01, '/config/cycle')
    menu(page, 'CYC-2025', 'Clone')
    expect(page.locator('#cf-my_start_date')).to_have_value('2026-06-01')
    page.get_by_role('button', name='Tạo bản clone').click()
    expect(page.get_by_text(re.compile(r'CYC-2026 \| Campus Hà Nội'))).to_be_visible()
    page.get_by_role('button', name='Kích hoạt').click()
    expect(page.locator('main').get_by_text('Active', exact=True).first).to_be_visible()
    expect(page.get_by_text('02/05/2026 Khóa điều chỉnh mục tiêu')).to_be_visible()
    page.get_by_role('tab', name='Policy đã chốt').click()
    expect(page.get_by_text('POL-2026 · Appraisal Policy 2026')).to_be_visible()
    expect(page.get_by_text('30 : 70')).to_be_visible()


@pytest.mark.ts('TS-21.2')
def test_ts21_2_no_policy_for_2028_blocks_activation(page: Page, login):
    login(CAHR_C01, '/config/cycle')
    page.get_by_role('button', name='Tạo chu kỳ').click()
    for f, v in [('cycle_name', 'Appraisal Year 2028'), ('start_date', '2028-01-01'),
                 ('goal_deadline', '2028-02-28'), ('my_start_date', '2028-06-01'), ('my_self_due', '2028-06-20'),
                 ('my_l1_due', '2028-07-15'), ('my_close_date', '2028-07-31'), ('ye_start_date', '2028-10-01'),
                 ('ye_self_due', '2028-10-31'), ('ye_l1_due', '2028-11-30'), ('norm_start', '2028-12-01'),
                 ('publish_start', '2028-12-21'), ('end_date', '2028-12-31')]:
        page.locator(f'#cf-{f}').fill(v)
    page.get_by_role('button', name='Tạo chu kỳ').click()
    page.get_by_role('button', name='Kích hoạt').click()
    expect(page.get_by_role('alert')).to_contain_text('Chưa có Appraisal Policy Active cho C01 năm 2028')
    expect(page.get_by_role('alert')).to_contain_text('Đã báo Corporate HR')
    bell = api('/api/notifications', token=token('EMP-004'))                    # Corporate HR in charge of C01
    assert bell[0]['event_code'] == 'CYCLE_NO_POLICY'


@pytest.mark.ts('TS-21.4')
def test_ts21_4_ratio_saved_with_reason_before_01_10_locked_after(page: Page, login):
    open_2026_and_go()
    login(CHR, '/config/policy/POL-2026')
    menu(page, 'POL-2026', 'Sửa')
    page.locator('#pf-self_weight').fill('35')
    page.locator('#pf-change_reason').fill('')
    save_policy(page)
    expect(page.locator('#pf-change_reason-msg')).to_contain_text('Ghi lý do thay đổi')
    page.locator('#pf-change_reason').fill('Thử tăng phần self')
    save_policy(page)
    expect(page.get_by_text('v3 · Thử tăng phần self')).to_be_visible()
    api('/api/demo/clock', {'date': '2026-10-01'}, token(CHR))
    page.reload()
    expect(page.get_by_text(re.compile('Khóa: CYC-2026 C0\\d đã sang Year-End')).first).to_be_visible()
    menu(page, 'POL-2026', 'Sửa')
    expect(page.locator('#pf-self_weight')).to_be_disabled()                      # a locked field stays a field (CR-010)
    expect(page.locator('#pf-l1')).to_be_disabled()
    expect(page.locator('#pf-l1')).to_have_value('65')                            # 100 - 35 (self saved above), by the system


@pytest.mark.ts('TS-21.5')
def test_ts21_5_switch_off_pol_2026_is_blocked(page: Page, login):
    open_2026_and_go()
    login(CHR, '/config/policy')
    switch = page.get_by_role('switch', name='Bật / tắt POL-2026', exact=True)
    expect(switch).to_be_disabled()
    page.get_by_role('link', name='Appraisal Policy 2026').click()
    expect(page.get_by_text('Không tắt được: còn 5 chu kỳ chưa Closed đã chốt policy này')).to_be_visible()


@pytest.mark.ts('TS-23.1')
def test_ts23_1_duplicate_campus_blocks_clone_and_save(page: Page, login):
    login(CHR, '/config/policy')
    menu(page, 'POL-2026', 'Clone')
    expect(page.locator('#pf-code')).to_be_disabled()                               # DR-44: the code is made on save
    expect(page.locator('#pf-code')).to_have_attribute('placeholder', 'Mã tự sinh sau khi lưu')
    page.get_by_role('button', name='Tạo bản clone').click()
    expect(page.get_by_text('C01, C02, C03, C04, C05 đã thuộc POL-2026')).to_be_visible()
    expect(page.get_by_role('switch', name='Bật / tắt POL-2026-02')).to_be_disabled()
    base = page.url.split('/config')[0]
    page.goto(base + '/config/policy')
    for code in ('POL-2027', 'POL-2027-C05'):
        page.get_by_role('switch', name=f'Bật / tắt {code}', exact=True).click()
        expect(page.get_by_role('switch', name=f'Bật / tắt {code}', exact=True)).to_be_checked()
    page.goto(base + '/config/policy/POL-2027')       # G4.3 F2: fresh page, no toast or list refetch left from the switches
    menu(page, 'POL-2027', 'Sửa')
    expect(page.locator('#pf-campuses')).to_be_enabled()
    page.locator('#pf-campuses').click()                                          # multi-select dropdown (CR-010)
    c05 = page.get_by_role('checkbox', name='C05')
    c05.click()
    expect(c05).to_be_checked()
    page.keyboard.press('Escape')
    expect(c05).to_have_count(0)                                                  # dropdown closed before typing on
    expect(page.locator('#pf-campuses-value')).to_contain_text('C05')
    page.locator('#pf-change_reason').fill('Thêm C05')
    page.get_by_role('button', name='Lưu policy').click()
    expect(page.locator('#pf-campuses-msg')).to_contain_text('C05 đã thuộc POL-2027-C05', timeout=15_000)


@pytest.mark.ts('TS-30.1')
def test_ts30_1_four_bad_values_each_refused(page: Page, login):
    login(CHR, '/config/policy/POL-2027')
    menu(page, 'POL-2027', 'Sửa')
    page.locator('#pf-change_reason').fill('Kiểm tra khi lưu')
    for field, value, msg in [('goal_resubmit_days', '30', 'nhỏ hơn số ngày khóa'), ('self_weight', '105', 'số nguyên từ 0 đến 100'),
                              ('goal_lock_days', '0', 'ít nhất là 1'), ('l1_late_last_date', '', 'bắt buộc')]:
        before = page.locator(f'#pf-{field}').input_value()
        page.locator(f'#pf-{field}').fill(value)
        save_policy(page)
        expect(page.locator(f'#pf-{field}-msg')).to_contain_text(msg)
        page.locator(f'#pf-{field}').fill(before)


@pytest.mark.req('DR-33')
def test_8_4_lists_21_types_and_switches_one_off(page: Page, login):
    login(CHR, '/config/notification')
    expect(page.get_by_text('21 loại')).to_be_visible()      # v19: + GOAL_SUBMIT_REMINDER, REQUEST_APPROVED, TEMPLATE_APPLY_REMINDER
    page.get_by_role('switch', name='Bật / tắt Chưa có Appraisal Policy để kích hoạt chu kỳ').click()
    expect(page.get_by_text('đã tắt, hệ thống không gửi loại này')).to_be_visible()
    rows = api('/api/notification-settings', token=token(CHR))['rows']
    assert [r['enabled'] for r in rows if r['event_code'] == 'CYCLE_NO_POLICY'] == [False]


@pytest.mark.req('PM-38')
def test_8_4_read_only_for_an_employee(page: Page, login):
    """v21 (CR-024, decision 0025): an Employee opens 8.4 from the menu, reads the 21 types, no switch, Xem chi tiết only."""
    login('EMP-022', '/config/notification')
    expect(page.get_by_text('21 loại')).to_be_visible()
    expect(page.get_by_text('Chỉ Corporate HR bật / tắt và sửa; bạn chỉ xem.')).to_be_visible()
    expect(page.get_by_role('switch')).to_have_count(0)
    page.get_by_label('Tìm loại thông báo').fill('YE_L1_LATE_REMINDER')                 # the table has pages: find the row
    page.get_by_role('button', name='Thao tác: L1 chấm Year-End trễ hạn').click()
    expect(page.get_by_role('menuitem', name='Sửa')).to_have_count(0)
    page.get_by_role('menuitem', name='Xem chi tiết').click()
    expect(page.locator('#nd-template')).to_be_disabled()
    expect(page.locator('#nd-offsets')).to_be_disabled()
    expect(page.get_by_role('button', name='Lưu thông báo')).to_have_count(0)
    page.locator('[data-slot="button"]', has_text='Đóng').click()                     # the footer button (the X is "Đóng" too)
    expect(page.locator('#nd-template')).to_have_count(0)


@pytest.mark.br('DR-45', 'DR-44')
def test_corporate_hr_creates_a_cycle_for_a_campus(page: Page, login):
    login(CHR, '/config/cycle')
    page.get_by_role('button', name='Tạo chu kỳ').click()
    page.locator('#cf-org_code').click()
    page.get_by_role('option', name='C03').click()
    for f, v in [('goal_deadline', '2027-02-28'), ('my_start_date', '2027-06-01'), ('my_self_due', '2027-06-20'),
                 ('my_l1_due', '2027-07-15'), ('my_close_date', '2027-07-31'), ('ye_start_date', '2027-10-01'),
                 ('ye_self_due', '2027-10-31'), ('ye_l1_due', '2027-11-30'), ('norm_start', '2027-12-01'),
                 ('publish_start', '2027-12-21'), ('start_date', '2027-01-01'), ('end_date', '2027-12-31'),
                 ('cycle_name', 'Appraisal Year 2027')]:
        page.locator(f'#cf-{f}').fill(v)
    page.get_by_role('button', name='Tạo chu kỳ').click()
    expect(page.get_by_role('heading', name='Appraisal Year 2027 · C03')).to_be_visible()
    expect(page.get_by_text(re.compile(r'CYC-2027 \| Campus'))).to_be_visible()
