"""INC-3 E2E (plan section 8, rule 5): main path of each INC-3 TS with the accounts of the TS, on menus 2.1 and 2.2.
Other branches are API tests in backend/tests/test_inc3_*.py. Published templates come from scenario S-TPL2026 (real
service calls: EMP-004 publishes the 8 templates on 05/01/2026), never from writes into the database. CR-013: forms in
a drawer (create / edit, "Tạo KPI mới" on top of the template drawer), row and header actions in the ⋮ menu.
CR-014: KRA / KPI on and off, Mô tả of a template."""
import re

import pytest
from conftest import api, menu, token
from playwright.sync_api import Page, expect

CHR = 'EMP-004'           # Corporate HR who published the 7 templates (Template_Library, v20)
CAHR_C01 = 'EMP-027'      # Campus HR C01 (TS-29.1)


def publish_2026() -> None:
    api('/api/demo/scenarios/S-TPL2026', {}, token(CHR))


def tab(page: Page, name: str) -> None:
    page.get_by_role('tab', name=name).click()


def weight(page: Page, label: str, value: str) -> None:
    page.get_by_label(label, exact=True).fill(value)


def new_template(page: Page) -> None:
    """2.2: "Tạo template" opens the wide template drawer."""
    page.get_by_role('button', name='Tạo template').click()
    expect(page.get_by_role('dialog', name='Tạo template')).to_be_visible()
    expect(page.locator('#te-campus')).not_to_contain_text('C01')                   # Cơ sở áp dụng empty: HR picks (0019 B2)
    expect(page.locator('#te-version')).to_have_value('—')                           # no version before publish (0019 B3)


def new_kpi(page: Page) -> None:
    """2.1: "Tạo KPI" under the opened KRA (the first one is open at first; the toolbar one is first, CR-015) opens the KPI drawer."""
    page.get_by_role('button', name='Tạo KPI').last.click()
    expect(page.get_by_role('dialog', name='Tạo KPI')).to_be_visible()


@pytest.mark.ts('TS-03.1')
def test_ts03_1_new_template_with_3_kpi_gets_default_rubric(page: Page, login):
    login(CHR, '/library/templates')
    new_template(page)
    page.locator('#te-name').fill('Facilities Team Template')
    page.locator('#te-description').fill('Dùng cho tổ cơ sở vật chất')                    # CR-014 mục 3
    for kra, kpis in (('KRA-07', ['OPS-01', 'OPS-03']), ('KRA-09', ['VB-01'])):
        page.locator('#te-add-kra').click()
        page.get_by_role('option', name=re.compile(kra)).click()
        for kpi in kpis:
            page.locator(f'#te-add-{kra}').click()
            page.get_by_role('option', name=re.compile(kpi)).click()
    page.locator('#te-kra-KRA-07').fill('90')
    page.locator('#te-kra-KRA-09').fill('10')
    weight(page, 'Trọng số OPS-01 trong KRA-07', '60')
    weight(page, 'Trọng số OPS-03 trong KRA-07', '40')
    weight(page, 'Trọng số VB-01 trong KRA-09', '100')
    page.get_by_role('button', name='Tạo template').click()
    expect(page.get_by_text(re.compile(r'^TPL-01 \| Cập nhật lần cuối'))).to_be_visible()      # Draft: no version yet (0019 B3)
    tab(page, 'Thông tin')
    expect(page.get_by_text('Dùng cho tổ cơ sở vật chất')).to_be_visible()
    tab(page, 'Rubric')
    for kpi in ('OPS-01', 'OPS-03', 'VB-01'):
        page.get_by_role('button', name=re.compile(kpi)).click()
        expect(page.locator('section[aria-label^="Rubric"] tbody tr')).to_have_count(10)
        expect(page.locator('section[aria-label^="Rubric"]').get_by_text('Default', exact=True)).to_be_visible()
    expect(page.get_by_text('Từ 5.2 điểm / 5 trở lên')).to_be_visible()           # VB-01 is Number, target 4: 130% × 4 (BR-05.1)


@pytest.mark.ts('TS-04.1')
def test_ts04_1_edit_description_reset_range_reset_both(page: Page, login):
    login(CHR, '/library/templates/TPL-TCH')                                     # 01/01/2026: TPL-TCH still Draft
    tab(page, 'Rubric')
    page.get_by_role('button', name=re.compile('ACA-01')).click()                # Customized: description by teaching standard
    page.get_by_role('button', name='Sửa rubric').click()
    page.get_by_label('Description 2A').fill('Giáo án đạt chuẩn, được tổ chuyên môn chọn làm mẫu')
    page.get_by_role('button', name='Lưu rubric').click()
    rubric = page.locator('section[aria-label="Rubric ACA-01"]')
    expect(rubric.get_by_text('Giáo án đạt chuẩn, được tổ chuyên môn chọn làm mẫu')).to_be_visible()
    expect(rubric.get_by_text('Customized', exact=True)).to_be_visible()
    page.get_by_role('button', name='Reset To Default').click()
    page.get_by_role('menuitem', name='Chỉ achievement range').click()
    page.get_by_role('dialog').get_by_role('button', name='Reset To Default').click()
    expect(page.get_by_role('dialog')).to_have_count(0)                          # confirm closed before the next menu
    expect(rubric.get_by_text('Giáo án đạt chuẩn, được tổ chuyên môn chọn làm mẫu')).to_be_visible()   # description kept
    expect(rubric.get_by_text('Customized', exact=True)).to_be_visible()
    page.get_by_role('button', name='Reset To Default').click()
    page.get_by_role('menuitem', name='Cả range và description').click()
    page.get_by_role('dialog').get_by_role('button', name='Reset To Default').click()
    expect(rubric.get_by_text('Default', exact=True)).to_be_visible()
    expect(rubric.get_by_text('Giáo án đạt chuẩn, được tổ chuyên môn chọn làm mẫu')).to_have_count(0)


@pytest.mark.ts('TS-05.1')
def test_ts05_1_rubric_chung_of_tpl_ast_moves_the_kpis_still_default(page: Page, login):
    login(CHR, '/library/templates/TPL-AST')                                     # 01/01/2026: TPL-AST still Draft
    tab(page, 'Rubric')
    page.get_by_role('button', name=re.compile('Rubric chung')).click()
    chung = page.locator('section[aria-label="Rubric chung TPL-AST"]')
    expect(chung.get_by_text('ACA-02, COM-02, COM-03, VB-04')).to_be_visible()  # KPI still Default (CR-011)
    page.get_by_role('button', name='Reset To Default').click()                  # start from Rating_Scale
    page.get_by_role('menuitem', name='Cả range và description').click()
    page.get_by_role('dialog').get_by_role('button', name='Reset To Default').click()
    expect(chung.get_by_text('Default', exact=True)).to_be_visible()
    page.get_by_role('button', name='Sửa rubric chung').click()
    dialog = page.get_by_role('dialog')
    for level, value in (('1A', '125'), ('1B', '112')):
        dialog.get_by_label(f'From {level}').fill(value)
    dialog.get_by_label('Enable Rating 1A').click()                              # 1A on → off
    dialog.get_by_role('button', name='Lưu rubric').click()
    expect(page.get_by_role('dialog')).to_have_count(0)
    expect(chung.get_by_text('Customized', exact=True)).to_be_visible()
    for kpi in ('ACA-02', 'COM-02', 'COM-03', 'VB-04'):
        page.get_by_role('button', name=re.compile(kpi)).click()
        section = page.locator(f'section[aria-label="Rubric {kpi}"]')
        expect(section.get_by_text('Đã tắt · range gộp vào 1B')).to_be_visible()
        expect(section.get_by_text('Gồm cả range của 1A: Từ 112% trở lên')).to_be_visible()
        expect(section.get_by_text('Default', exact=True)).to_be_visible()
    page.get_by_role('button', name=re.compile('ACA-01')).click()                # customized on its own: kept
    section = page.locator('section[aria-label="Rubric ACA-01"]')
    expect(section.get_by_text('Từ 130% trở lên')).to_be_visible()
    expect(section.get_by_text('Đã tắt · range gộp vào 1B')).to_have_count(0)


@pytest.mark.ts('TS-06.1')
def test_ts06_1_draft_at_80_percent_saves_but_publish_is_blocked(page: Page, login):
    login(CHR, '/library/templates/TPL-DRAFT')
    menu(page, 'TPL-DRAFT', 'Sửa')
    expect(page.get_by_text('Tổng trọng số KRA phải đủ 100% để Publish (đang 80%).')).to_be_visible()
    page.get_by_role('button', name='Lưu template').click()
    expect(page.get_by_text('Đã lưu TPL-DRAFT')).to_be_visible()
    expect(page.get_by_role('button', name='Publish')).to_be_disabled()
    expect(page.locator('main').get_by_role('status')).to_contain_text('Tổng trọng số KRA 80%, cần 100%')


@pytest.mark.ts('TS-19.1')
def test_ts19_1_weights_required_and_new_kpi_in_the_template(page: Page, login):
    login(CHR, '/library/templates')
    new_template(page)
    page.locator('#te-name').fill('Facilities Staff Template v2')
    page.locator('#te-add-kra').click()
    page.get_by_role('option', name=re.compile('KRA-07')).click()
    page.locator('#te-add-KRA-07').click()
    page.get_by_role('option', name=re.compile('OPS-03')).click()
    page.get_by_role('button', name='Tạo template').click()
    expect(page.locator('#te-kra-KRA-07-msg')).to_contain_text('Bắt buộc nhập trọng số KRA, lớn hơn 0%')
    page.locator('#te-kra-KRA-07').fill('100')
    weight(page, 'Trọng số OPS-03 trong KRA-07', '0')
    page.get_by_role('button', name='Tạo KPI mới').click()
    page.locator('#kf-kpi_name').fill('Facility Request Closure')
    page.locator('#kf-description').fill('Tỷ lệ phiếu sửa chữa đóng đúng hạn')
    page.locator('#kf-target').fill('90')
    page.get_by_role('button', name='Thêm vào template').click()
    expect(page.get_by_role('dialog', name=re.compile('Tạo KPI mới'))).to_have_count(0)   # the template drawer stays
    weight(page, 'Trọng số Facility Request Closure trong KRA-07', '100')
    page.get_by_role('button', name='Tạo template').click()                          # docs v26: OPS-03 at 0% is refused (DR-10)
    expect(page.get_by_role('cell').filter(has=page.get_by_label('Trọng số OPS-03 trong KRA-07'))).to_contain_text('Trọng số KPI phải lớn hơn 0%')
    weight(page, 'Trọng số OPS-03 trong KRA-07', '40')
    weight(page, 'Trọng số Facility Request Closure trong KRA-07', '60')
    expect(page.get_by_label('Trọng số hiệu lực Facility Request Closure')).to_have_value('60')
    page.get_by_role('button', name='Tạo template').click()
    expect(page.get_by_text(re.compile(r'^TPL-01 \| Cập nhật lần cuối'))).to_be_visible()      # Draft: no version yet (0019 B3)
    card = page.get_by_role('listitem').filter(has_text='OPS-04')                    # tab KRA & KPI: KPI as cards (CR-015 mục 6)
    expect(card.get_by_text('Draft', exact=True)).to_be_visible()
    page.goto(page.url.split('/library')[0] + '/library/kpi/OPS-04')
    expect(page.get_by_text('Facility Request Closure').first).to_be_visible()
    expect(page.locator('main').get_by_text('Draft', exact=True).first).to_be_visible()


@pytest.mark.ts('TS-25.1')
def test_ts25_1_fix_weights_publish_revoke_delete(page: Page, login):
    login(CHR, '/library/templates/TPL-DRAFT')
    menu(page, 'TPL-DRAFT', 'Sửa')
    page.locator('#te-kra-KRA-07').fill('90')
    page.get_by_role('button', name='Lưu template').click()
    page.get_by_role('button', name='Publish').click()
    page.get_by_role('dialog').get_by_role('button', name='Publish').click()
    expect(page.locator('main').get_by_text('Published', exact=True).first).to_be_visible()
    page.get_by_role('button', name='Revoke').click()
    page.locator('#rv-reason').fill('Chưa dùng, soạn lại')
    page.get_by_role('dialog').get_by_role('button', name='Revoke').click()
    expect(page.locator('main').get_by_text('Revoked', exact=True).first).to_be_visible()
    menu(page, 'TPL-DRAFT', 'Xóa')
    page.get_by_role('dialog').get_by_role('button', name='Xóa template').click()
    expect(page).to_have_url(re.compile('/library/templates$'))
    expect(page.locator('table').get_by_text('TPL-DRAFT')).to_have_count(0)


@pytest.mark.ts('TS-29.1')
def test_ts29_1_target_locked_in_published_templates_campus_hr_reads(page: Page, login):
    publish_2026()
    login(CHR, '/library/kpi/ACA-01')
    expect(page.get_by_role('button', name='Hủy kích hoạt')).to_be_disabled()
    menu(page, 'ACA-01', 'Sửa')
    expect(page.locator('#kf-target')).to_be_disabled()
    expect(page.locator('#kf-target-msg')).to_contain_text('TPL-AST, TPL-COOR, TPL-SRT, TPL-TCH')
    login(CAHR_C01, '/library/kpi/ACA-01')
    expect(page.get_by_role('heading', name='Classroom Observation Score')).to_be_visible()
    expect(page.get_by_role('button', name=re.compile('^Thao tác'))).to_have_count(0)     # nothing to do: no ⋮
    expect(page.get_by_role('button', name='Hủy kích hoạt')).to_have_count(0)


@pytest.mark.ts('TS-29.2')
def test_ts29_2_number_kpi_cannot_be_cumulative(page: Page, login):
    login(CHR, '/library/kpi')
    new_kpi(page)
    page.locator('#kf-kra_code').click()
    page.get_by_role('option', name=re.compile('KRA-03')).click()
    page.locator('#kf-kpi_name').fill('Parent Event Score')
    page.locator('#kf-description').fill('Điểm khảo sát sau sự kiện phụ huynh')
    page.locator('#kf-progress_type').click()
    page.get_by_role('option', name=re.compile('^Number')).click()
    page.locator('#kf-cumulative').click()
    page.get_by_role('option', name=re.compile('^Y')).click()
    page.locator('#kf-target').fill('4')
    page.get_by_role('dialog').get_by_role('button', name='Tạo KPI').click()
    expect(page.locator('#kf-cumulative-msg')).to_contain_text('Chỉ KPI cách đo Percentage được cộng dồn')
    expect(page.get_by_role('dialog', name='Tạo KPI')).to_be_visible()             # refused: the drawer stays open


@pytest.mark.ts('TS-29.3')
def test_ts29_3_number_kpi_cannot_be_lower_is_better(page: Page, login):
    """G4.3 Q2, CR-012: chiều tốt Lower only with Percentage (BR-42.4); the reason shows under "Chiều tốt"."""
    login(CHR, '/library/kpi')
    new_kpi(page)
    page.locator('#kf-kra_code').click()
    page.get_by_role('option', name=re.compile('KRA-07')).click()
    page.locator('#kf-kpi_name').fill('Safety Incidents')
    page.locator('#kf-description').fill('Số sự cố an toàn trong năm (càng thấp càng tốt)')
    page.locator('#kf-progress_type').click()
    page.get_by_role('option', name=re.compile('^Number')).click()
    page.locator('#kf-direction').click()
    page.get_by_role('option', name=re.compile('^Lower')).click()
    page.locator('#kf-target').fill('2')
    page.get_by_role('dialog').get_by_role('button', name='Tạo KPI').click()
    expect(page.locator('#kf-direction-msg')).to_contain_text('KPI cách đo Number chỉ có chiều tốt Higher')
    expect(page.get_by_role('dialog', name='Tạo KPI')).to_be_visible()             # refused: the drawer stays open
    page.locator('#kf-progress_type').click()
    page.get_by_role('option', name=re.compile('^Percentage')).click()
    page.get_by_role('dialog').get_by_role('button', name='Tạo KPI').click()
    expect(page.get_by_text('Đã tạo OPS-04 (Draft)')).to_be_visible()
    expect(page.get_by_role('dialog')).to_have_count(0)


@pytest.mark.br('BR-42.1')
def test_2_1_is_one_list_each_kpi_under_its_kra(page: Page, login):
    """Decision 0012 A2, CR-013 mục 2 (sample UI): a table of KRA; opening a KRA shows its KPI as cards with "Tạo KPI".
    Corporate HR has Tạo KRA / Tạo KPI; Campus HR reads Active KPIs only (ACA-06 Inactive is not listed)."""
    login(CHR, '/library/kpi')
    expect(page.get_by_role('tab')).to_have_count(0)
    expect(page.get_by_text('9 KRA · 24 KPI')).to_be_visible()
    expect(page.get_by_role('button', name='Thu Teaching Quality')).to_have_attribute('aria-expanded', 'true')   # first KRA open
    page.get_by_role('button', name='Mở Operational Excellence').click()
    ops02 = page.get_by_role('listitem').filter(has_text='OPS-02')
    expect(ops02).to_contain_text('Work Errors')
    expect(ops02).to_contain_text('Lower')
    expect(ops02.get_by_text('Active', exact=True)).to_be_visible()                       # status badge on the card
    menu(page, 'OPS-02')
    expect(page.get_by_role('menuitem')).to_have_text(['Xem chi tiết', 'Sửa', 'Hủy kích hoạt'])
    page.keyboard.press('Escape')
    expect(page.get_by_role('button', name='Tạo KRA')).to_be_visible()
    page.get_by_role('button', name='Thu Operational Excellence').click()
    expect(page.get_by_role('link', name='Work Errors')).to_have_count(0)
    login(CAHR_C01, '/library/kpi')
    expect(page.get_by_role('link', name='Classroom Observation Score')).to_be_visible()
    page.get_by_placeholder(re.compile('Tìm mã hoặc tên')).fill('Exam Paper')
    expect(page.get_by_text('Không có KRA hoặc KPI nào khớp')).to_be_visible()
    expect(page.get_by_role('button', name='Tạo KPI')).to_have_count(0)
    expect(page.get_by_role('button', name='Tạo KRA')).to_have_count(0)


@pytest.mark.br('BR-42.1')
def test_kra_and_kpi_are_switched_off_and_on(page: Page, login):
    """Decision 0014 B2 (CR-014 mục 1): Kích hoạt / Hủy kích hoạt is the normal on / off of 2.1. ACA-06 (Inactive, target
    80) goes back to Active from its page; KRA-08 goes off and on from the ⋮ of its row."""
    login(CHR, '/library/kpi/ACA-06')
    expect(page.get_by_role('button', name='Hủy kích hoạt')).to_have_count(0)            # only the button that fits Inactive
    page.get_by_role('button', name='Kích hoạt', exact=True).click()
    expect(page.get_by_text('Đã kích hoạt ACA-06 (Active)')).to_be_visible()
    expect(page.get_by_role('button', name='Hủy kích hoạt')).to_be_enabled()
    page.goto(page.url.split('/library')[0] + '/library/kpi')
    menu(page, 'KRA-08', 'Hủy kích hoạt')
    expect(page.get_by_text('Đã hủy kích hoạt KRA-08 (Inactive)')).to_be_visible()
    expect(page.get_by_role('row', name=re.compile('KRA-08')).get_by_text('Inactive', exact=True)).to_be_visible()
    menu(page, 'KRA-08', 'Kích hoạt')
    expect(page.get_by_text('Đã kích hoạt KRA-08 (Active)')).to_be_visible()


@pytest.mark.req('PM-05')
def test_2_2_status_tabs_and_row_menu(page: Page, login):
    """CR-013 mục 3 (sample UI): status tabs with counts; the ⋮ menu of a row holds words (Xóa red, last)."""
    publish_2026()
    login(CHR, '/library/templates')
    status = page.get_by_role('tablist', name='Lọc theo status')                         # 0024 B3: cards Academic / Non-Academic above
    expect(status.get_by_role('tab', name=re.compile('^Tất cả'))).to_have_attribute('aria-selected', 'true')
    status.get_by_role('tab', name=re.compile('^Draft')).click()
    expect(page.locator('main tbody tr')).to_have_count(1)                                 # TPL-DRAFT only
    menu(page, 'TPL-DRAFT')
    expect(page.get_by_role('menuitem')).to_have_text(['Xem chi tiết', 'Sửa', 'Xóa'])
