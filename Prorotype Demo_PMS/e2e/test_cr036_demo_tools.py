"""CR-036 E2E: dedicated Case study card on Demo tools, B1..B5 order, run CS-GV-1, verify TPL-TCH v2."""
import re

from playwright.sync_api import Page, expect

CHR = 'EMP-004'


def test_cr036_demo_tools_case_study_card_and_run_b1(page: Page, login):
    login(CHR, '/demo')
    cs_heading = page.get_by_text('Case study: Giáo viên (dùng khi quay video demo)', exact=True)
    std_heading = page.get_by_text('Scenario', exact=True)
    expect(cs_heading).to_be_visible()
    expect(std_heading).to_be_visible()

    # Case study card is above the standard Scenario card
    cs_box = cs_heading.bounding_box()
    std_box = std_heading.bounding_box()
    assert cs_box is not None and std_box is not None and cs_box['y'] < std_box['y']

    cs_card = cs_heading.locator('xpath=ancestor::div[@data-slot="card"][1]')
    std_card = std_heading.locator('xpath=ancestor::div[@data-slot="card"][1]')
    expect(cs_card.get_by_text('Mỗi bước dựng lại dữ liệu từ đầu tới hết bước đó; chạy theo thứ tự B1 → B5.')).to_be_visible()

    # Steps B1..B5 appear in exact order with dd/mm/yyyy dates inside Case study card, and NOT in Scenario card
    rows = cs_card.locator('.rounded-lg.border')
    expect(rows).to_have_count(5)
    expected = [
        ('CS-GV-1', '20/12/2026', 'B1 · HR thiết lập danh mục Giáo viên 2027'),
        ('CS-GV-2', '01/03/2027', 'B2 · Mở chu kỳ 2027 campus C01'),
        ('CS-GV-3', '01/08/2027', 'B3 · Mid-Year 2027 hoàn tất'),
        ('CS-GV-4', '01/12/2027', 'B4 · Year-End 2027'),
        ('CS-GV-5', '21/12/2027', 'B5 · Chuẩn hóa và công bố kết quả 2027'),
    ]
    for idx, (code, date_vn, title_part) in enumerate(expected):
        row = rows.nth(idx)
        expect(row).to_contain_text(code)
        expect(row).to_contain_text(date_vn)
        expect(row).to_contain_text(title_part)
        expect(std_card.get_by_text(code, exact=True)).to_have_count(0)

    # Run B1 (CS-GV-1) via button click and check TPL-TCH is now Published v2
    rows.nth(0).get_by_role('button', name='Chạy', exact=True).click()
    expect(page.get_by_text('Đã dựng CS-GV-1')).to_be_visible(timeout=60000)

    page.goto('http://localhost:5181/library/templates/TPL-TCH')
    page.wait_for_load_state('networkidle')
    expect(page.get_by_text(re.compile(r'TPL-TCH.*Version 2'))).to_be_visible()
    expect(page.get_by_text('Published', exact=True).first).to_be_visible()
    expect(page.get_by_text('Ngày hệ thống 20/12/2026')).to_be_visible()
    page.get_by_role('tab', name='Thông tin').click()
    expect(page.get_by_text('Bản 2027 theo case study')).to_be_visible()
    page.get_by_role('tab', name='KRA & KPI').click()
    expect(page.get_by_text('ACA-07')).to_be_visible()
    page.get_by_role('button', name='Mở Student Support & Fair Assessment').click()
    expect(page.get_by_text('KPI-01')).to_be_visible()
    expect(page.get_by_text('KPI-02')).to_be_visible()
