"""CR-025 E2E (decision 0027): the new paths of the Mid-Year review screens: the drawer of a KPI with Trước / Sau (saves
before it moves), the tab Tổng kết (TS-42.1), replies and reactions (TS-09.2, TS-09.3), the status names, and the
double-click that opens the detail of a row (menu 5, a library list). The old paths changed to the new screens are in
test_inc6_midyear.py. Rules and edge cases are API tests in backend/tests/test_inc6_cr025_*.py."""
import re

import pytest
from conftest import token
from inc6_comments import say
from playwright.sync_api import Page, expect
from test_inc6_midyear import call, clock, draft, drawer, open_kpi, pick_level, scenario, submit

PDF = {'name': 'tong_ket_6_thang.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF-1.4 tong ket'}


def kpi_block(emp: str, code: str) -> dict:
    """The KPI `code` of the Mid-Year block of GS-2026-039 as `emp` reads it."""
    b = call('GET', '/api/goal-sheets/GS-2026-039/mid-year', token(emp))
    return next(p for k in b['kras'] for p in k['kpis'] if p['kpi_code'] == code)


@pytest.mark.ts('TS-36.1')
def test_sau_and_truoc_save_a_change_before_moving(page: Page, login):
    scenario('S-MY2026')
    login('EMP-022', '/my-review')
    d = open_kpi(page, 'ACA-01')
    expect(d).to_contain_text('KPI 1 / 11')
    d.get_by_label('Achievement (Emp.)').fill('80')
    pick_level(page, d, '3A')
    expect(d.get_by_role('tab', name=re.compile('^Đánh giá'))).to_contain_text('đã đủ')           # the ✓ of the tab
    d.get_by_role('button', name='Sau').click()
    expect(page.get_by_text('Đã lưu nháp ACA-01')).to_be_visible()                               # saved before moving
    expect(d).to_contain_text('KPI 2 / 11')
    expect(d).to_contain_text('ACA-02')
    d.get_by_label('Achievement (Emp.)').fill('95')
    d.get_by_role('button', name='Hủy').click()                                                  # a change not saved: asks first
    expect(page.get_by_role('dialog', name='Bỏ thay đổi chưa lưu?')).to_be_visible()
    page.get_by_role('dialog', name='Bỏ thay đổi chưa lưu?').get_by_role('button', name='Bỏ thay đổi').click()
    expect(page.locator('[data-slot=sheet-content]')).to_have_count(0)
    d = open_kpi(page, 'ACA-01')
    expect(d.get_by_label('Achievement (Emp.)')).to_have_value('80')
    expect(d.get_by_role('combobox', name='Mức')).to_contain_text('3A')
    d.get_by_role('button', name='Sau').click()
    expect(d.get_by_label('Achievement (Emp.)')).to_have_value('')                                # ACA-02: the 95 was thrown away


@pytest.mark.ts('TS-42.1')
def test_ts42_1_summary_tab_then_submit(page: Page, login):
    scenario('S-MY2026')
    draft('GS-2026-022', 'EMP-022', 'Employee')
    login('EMP-022', '/my-review')
    page.get_by_role('tab', name='Tổng kết').click()
    page.get_by_label('Thành tích nổi bật').fill('Hoàn thành 20 giờ bồi dưỡng chuyên môn.')
    page.get_by_label('Kế hoạch nửa cuối năm').fill('Học thêm khóa phương pháp dạy tích cực.')
    page.get_by_role('button', name='Lưu', exact=True).click()                                    # a draft with empty boxes saves
    expect(page.get_by_text('Đã lưu Tổng kết')).to_be_visible()
    submit(page, 'Submit tự đánh giá')                                            # bản 24: the first Submit stops on the 3 empty boxes
    expect(page.get_by_text('Chưa Submit được: 3 nhận xét tổng kết cần bổ sung')).to_be_visible()
    for box in ('Điểm mạnh', 'Khó khăn gặp phải', 'Cần cải thiện'):                     # each one named (BR-47.1)
        expect(page.get_by_text(f'Nhập "{box}" trước khi Submit')).to_be_visible()
    login('EMP-020', '/team-review/GS-2026-022')                                                  # before Submit: hidden from the L1
    page.get_by_role('tab', name='Tổng kết').click()
    expect(page.locator('main')).to_contain_text('Nhân viên chưa Submit tự đánh giá Mid-Year')
    expect(page.get_by_text('Hoàn thành 20 giờ bồi dưỡng chuyên môn.')).to_have_count(0)
    login('EMP-022', '/my-review')                                                # fills the last 3 boxes, adds the PDF, Submits again
    page.get_by_role('tab', name='Tổng kết').click()
    for box, text in (('Điểm mạnh', 'Chủ động đổi mới giáo án.'), ('Khó khăn gặp phải', 'Lớp đông.'), ('Cần cải thiện', 'Quản lý thời gian.')):
        page.get_by_label(box).fill(text)
    page.locator('input[type=file]').set_input_files(PDF)
    expect(page.get_by_text('Đã tải tong_ket_6_thang.pdf')).to_be_visible()
    submit(page, 'Submit tự đánh giá')                                                             # what is typed is saved first
    expect(page.locator('main').get_by_text('Self Rated', exact=True).first).to_be_visible()
    login('EMP-020', '/team-review/GS-2026-022')
    page.get_by_role('tab', name='Tổng kết').click()
    expect(page.get_by_text('Hoàn thành 20 giờ bồi dưỡng chuyên môn.')).to_be_visible()
    expect(page.get_by_text('Học thêm khóa phương pháp dạy tích cực.')).to_be_visible()
    expect(page.get_by_text('Quản lý thời gian.')).to_be_visible()                                 # all 5 boxes and the file
    expect(page.get_by_role('button', name='tong_ket_6_thang.pdf')).to_be_visible()
    expect(page.get_by_text('Có kết quả khi cả hai bên đã Submit')).to_be_visible()                # CR-029: L1 not rated yet
    login('EMP-022', '/my-review')
    page.get_by_role('tab', name='Tổng kết').click()
    expect(page.get_by_label('Thành tích nổi bật')).to_have_count(0)                                # locked: read only now


@pytest.mark.ts('TS-09.2', 'TS-09.3')
def test_ts09_2_ts09_3_replies_and_reactions(page: Page, login):
    scenario('S-REQ2026')
    clock('2026-06-10')
    say('EMP-037', 'GS-2026-039', 'Điểm dự giờ còn dưới chuẩn, em xem lại phần hoạt động nhóm.', 'ACA-01')
    login('EMP-039', '/my-review')
    d = open_kpi(page, 'ACA-01')
    d.get_by_role('tab', name=re.compile('^Comment')).click()
    d.get_by_role('button', name='Trả lời Hoàng Gia Huy').click()
    d.get_by_role('textbox', name='Trả lời Hoàng Gia Huy').fill('Dạ em đã đăng ký dự giờ lại tháng 6.')
    d.get_by_role('button', name='Gửi: Trả lời Hoàng Gia Huy').click()
    expect(d.get_by_role('textbox', name='Trả lời Hoàng Gia Huy')).to_have_count(0)                   # sent: the reply box closes
    aca = kpi_block('EMP-039', 'ACA-01')
    assert [r['content'] for r in aca['comments'][0]['replies']] == ['Dạ em đã đăng ký dự giờ lại tháng 6.']
    reply_id = aca['comments'][0]['replies'][0]['id']
    say('EMP-037', 'GS-2026-039', 'Thầy sẽ dự giờ ngày 20/06.', None, reply_id)                       # a reply to the reply: one tier lower (BR-16.5)
    login('EMP-041', '/goal-setting/GS-2026-039?tab=mid-year')
    page.get_by_role('button', name=re.compile('^Comment')).click()
    expect(drawer(page)).to_contain_text('Thầy sẽ dự giờ ngày 20/06.')
    mine = drawer(page).get_by_role('list', name='Comment').locator('li').first
    mine.get_by_role('button', name='Cảm xúc').first.click()
    page.get_by_role('button', name='Thích', exact=True).click()                                      # Thích, then changed to Hoan hô
    expect(mine.get_by_role('button', name='Thích').first).to_be_visible()
    mine.get_by_role('button', name='Thích', exact=True).first.click()
    page.get_by_role('button', name='Hoan hô', exact=True).click()
    expect(mine.get_by_role('button', name='Hoan hô').first).to_be_visible()
    shown = kpi_block('EMP-041', 'ACA-01')['comments'][0]['reactions']
    assert shown['counts']['clap'] == 1 and shown['counts']['like'] == 0 and shown['mine'] == 'clap'
    assert [r for r in call('GET', '/api/notifications', token('EMP-039')) if 'cảm xúc' in str(r).lower()] == []   # no notification


@pytest.mark.ts('TS-36.1')
def test_status_names_and_double_click_opens_the_detail(page: Page, login):
    scenario('S-MY2026')
    login('EMP-037', '/team-review')
    expect(page.get_by_role('row').filter(has_text='Phan Trọng Nghĩa')).to_contain_text('Manager Rated')
    expect(page.get_by_role('row').filter(has_text='Huỳnh Minh Châu')).to_contain_text('Goal Submitted')
    expect(page.locator('main')).not_to_contain_text('MY Manager-Rated')
    page.get_by_role('row').filter(has_text='Phan Trọng Nghĩa').get_by_role('cell').nth(0).dblclick()   # the # cell: nothing to click inside
    expect(page).to_have_url(re.compile(r'/team-review/GS-2026-039'))
    login('EMP-004', '/library/kpi')                                                                 # a library list (2.1)
    page.get_by_role('row').filter(has_text='KRA-01').first.get_by_role('cell').nth(1).dblclick()     # after the open button
    expect(page).to_have_url(re.compile(r'/library/kra/KRA-01'))
    login('EMP-004', '/library/templates')                                                           # and 2.2
    page.get_by_role('row').filter(has_text='TPL-TCH').first.get_by_role('cell').nth(0).dblclick()
    expect(page).to_have_url(re.compile(r'/library/templates/TPL-TCH'))
