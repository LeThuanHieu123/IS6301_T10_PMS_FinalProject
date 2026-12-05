"""CR-015 E2E (decision 0015 B2 - B7): Tạo KPI on the 2.1 toolbar with the KRA chosen in the form; Tạo / Cập nhật
columns written by the system; Mô tả with format; ← on a detail page; tab KRA & KPI with two number cards, "Xem" rubric
and the big popup "Thêm KRA & KPI" (pick KPI of the library, then the weights)."""
import re

from conftest import WEB, api, token
from playwright.sync_api import Page, expect

CHR = 'EMP-004'           # Corporate HR, Phạm Đức Long


def test_tao_kpi_from_the_toolbar_chooses_its_kra_and_is_stamped(page: Page, login):
    login(CHR, '/library/kpi')
    tools = page.get_by_role('button', name=re.compile('^Tạo K'))
    expect(tools.nth(0)).to_have_text('Tạo KPI')                                        # left of Tạo KRA (sample UI)
    expect(tools.nth(1)).to_have_text('Tạo KRA')
    expect(page.get_by_role('columnheader', name='Tạo', exact=True)).to_be_visible()
    expect(page.get_by_role('columnheader', name='Cập nhật', exact=True)).to_be_visible()
    tools.nth(0).click()
    drawer = page.get_by_role('dialog', name='Tạo KPI')
    expect(drawer.locator('#kf-kra_code')).to_have_text('Chọn KRA')
    drawer.locator('#kf-kra_code').click()
    page.get_by_role('option', name=re.compile('^KRA-07')).click()
    drawer.locator('#kf-kpi_name').fill('Facility Request Closure')
    drawer.locator('#kf-description').fill('Tỷ lệ phiếu sửa chữa đóng đúng hạn')       # rich text editor (CR-015 mục 4)
    drawer.get_by_role('button', name='Đậm (Ctrl+B)').click()
    drawer.locator('#kf-target').fill('90')
    expect(drawer.locator('#kf-created-by')).to_have_attribute('placeholder', 'Hệ thống tự ghi khi lưu')
    drawer.get_by_role('button', name='Tạo KPI').click()
    expect(page.get_by_text('Đã tạo OPS-04 (Draft)')).to_be_visible()
    page.get_by_role('link', name='Operational Excellence').click()                      # the KRA page (CR-015 mục 5)
    expect(page.get_by_role('heading', name='Operational Excellence')).to_be_visible()
    page.get_by_role('tab', name=re.compile('^KPI')).click()
    card = page.get_by_role('listitem').filter(has_text='Facility Request Closure')
    expect(card).to_contain_text('Phạm Đức Long')                                        # Tạo · Cập nhật on the card
    page.get_by_role('button', name='Quay lại').click()
    expect(page).to_have_url(WEB + '/library/kpi')


def test_add_kra_kpi_from_the_tab_in_a_big_popup(page: Page, login):
    login(CHR, '/library/templates/TPL-DRAFT')
    expect(page.get_by_text('3 (80%)')).to_be_visible()                                  # Số KPI (tổng trọng số KRA)
    page.get_by_role('button', name='Xem rubric của OPS-01').click()
    expect(page.get_by_role('dialog', name=re.compile('^Rubric của OPS-01'))).to_be_visible()
    page.keyboard.press('Escape')
    page.get_by_role('button', name='Thêm KRA & KPI').click()
    popup = page.get_by_role('dialog', name='Thêm KPI từ library')
    expect(popup.get_by_text('Chỉ có KRA Active và KPI Active')).to_be_visible()
    popup.get_by_role('button', name='Mở Financial Discipline').click()
    popup.get_by_role('checkbox', name=re.compile('^Chọn FIN-02')).click()
    popup.get_by_role('button', name='Tiếp: nhập trọng số').click()
    weights = page.get_by_role('dialog', name='Trọng số của KRA, KPI')
    weights.get_by_label('Trọng số KRA KRA-08 (%)').fill('20')
    weights.get_by_label('Trọng số FIN-02 trong KRA-08 (%)').fill('100')
    expect(weights.get_by_text('100%', exact=True)).to_be_visible()                     # KRA total after adding
    weights.get_by_role('button', name='Xác nhận thêm').click()
    expect(page.get_by_text('Đã thêm 1 KPI vào TPL-DRAFT')).to_be_visible()
    expect(page.get_by_text('4 (100%)')).to_be_visible()
    expect(page.get_by_role('cell', name='Financial Discipline', exact=True)).to_be_visible()


def test_add_popup_only_on_an_editable_template_and_a_blank_weight_shows_under_its_input(page: Page, login):
    """Review CR-015 F4: no "Thêm KRA & KPI" on a Published template (like the Sửa button); a blank KRA weight is refused
    by the same check as the edit form and the reason shows under that input (BR-02.1)."""
    api('/api/demo/scenarios/S-TPL2026', {}, token(CHR))                                # TPL-TCH Published
    login(CHR, '/library/templates/TPL-TCH')
    page.get_by_role('tab', name='KRA & KPI').click()
    expect(page.get_by_text('Số KRA', exact=True)).to_be_visible()
    expect(page.get_by_role('button', name='Thêm KRA & KPI')).to_have_count(0)
    login(CHR, '/library/templates/TPL-DRAFT')
    page.get_by_role('button', name='Thêm KRA & KPI').click()
    popup = page.get_by_role('dialog', name='Thêm KPI từ library')
    popup.get_by_role('button', name='Mở Financial Discipline').click()
    popup.get_by_role('checkbox', name=re.compile('^Chọn FIN-02')).click()
    popup.get_by_role('button', name='Tiếp: nhập trọng số').click()
    weights = page.get_by_role('dialog', name='Trọng số của KRA, KPI')
    weights.get_by_label('Trọng số FIN-02 trong KRA-08 (%)').fill('100')                 # KRA weight left blank
    weights.get_by_role('button', name='Xác nhận thêm').click()
    expect(weights.locator('#ak-kra-KRA-08-msg')).to_have_text('Bắt buộc nhập trọng số KRA, lớn hơn 0% (BR-02.1)')
    expect(page.get_by_text('3 (80%)')).to_be_visible()                                  # nothing saved
