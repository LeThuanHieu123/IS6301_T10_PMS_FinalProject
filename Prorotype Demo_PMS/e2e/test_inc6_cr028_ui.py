"""CR-028 E2E (decision 0031): the Submit of a side stops on an empty box of Tổng kết and shows it under the box (B2); the
card "Tiến độ đánh giá" by the Submit button (B1); the boxes one per line (B3); the progress block of a Number KPI shows
its result, never "4,2%" (B8); "Mô tả KRA" always in the KRA frame (B7); "Tự nhận xét" (B9); the comment box holds its
tools, "Gửi" outside (B5). Only what is seen on the page; S-MY2026 (01/07/2026): EMP-022 has not rated yet."""
import re

import pytest
from conftest import token
from playwright.sync_api import Page, expect
from test_inc6_midyear import call, draft, drawer, open_kpi, scenario


@pytest.mark.ts('TS-42.1')
def test_submit_stops_on_an_empty_box_and_says_which(page: Page, login):
    scenario('S-MY2026')
    draft('GS-2026-022', 'EMP-022', 'Employee')                                                   # every KPI rated, no box written
    login('EMP-022', '/my-review')
    card = page.get_by_role('region', name='Tiến độ đánh giá')                                     # B1: in the row of Submit
    expect(card).to_contain_text('11 / 11')
    expect(card).to_contain_text('Còn 5 nhận xét bắt buộc chưa điền')
    page.get_by_role('button', name='Submit tự đánh giá', exact=True).click()
    page.get_by_role('dialog', name=re.compile('^Submit tự đánh giá')).get_by_role('button', name='Submit', exact=True).click()
    expect(page.get_by_text('Chưa Submit được: 5 nhận xét tổng kết cần bổ sung')).to_be_visible()
    expect(page.get_by_role('tab', name=re.compile('^Tổng kết'))).to_have_attribute('aria-selected', 'true')   # the page goes to the boxes
    expect(page.get_by_text('Nhập "Điểm mạnh" trước khi Submit')).to_be_visible()
    boxes = page.get_by_role('region', name='Tự đánh giá', exact=True).locator('textarea')
    expect(boxes).to_have_count(5)
    tops = [boxes.nth(i).bounding_box()['y'] for i in range(5)]                                    # B3: one box per line
    assert tops == sorted(tops) and len({round(t) for t in tops}) == 5
    for label, text in (('Thành tích nổi bật', 'Hoàn thành giáo án học kỳ 1.'), ('Điểm mạnh', 'Chủ động.'),
                        ('Khó khăn gặp phải', 'Lớp đông.'), ('Cần cải thiện', 'Quản lý thời gian.'), ('Kế hoạch nửa cuối năm', 'Học thêm.')):
        page.get_by_label(label).fill(text)
    expect(page.get_by_text('Nhập "Điểm mạnh" trước khi Submit')).to_have_count(0)                 # typing takes the reason away
    page.get_by_role('button', name='Submit tự đánh giá', exact=True).click()                       # what is typed is saved first
    page.get_by_role('dialog', name=re.compile('^Submit tự đánh giá')).get_by_role('button', name='Submit', exact=True).click()
    expect(page.locator('main').get_by_text('Self Rated', exact=True).first).to_be_visible()
    expect(page.get_by_role('region', name='Tự đánh giá', exact=True)).to_contain_text('Đã điền 5 / 5 nhận xét')


@pytest.mark.ts('TS-36.1')
def test_progress_block_one_shape_and_a_number_kpi_has_no_percent(page: Page, login):
    scenario('S-MY2026')
    login('EMP-022', '/my-review')
    d = open_kpi(page, 'COM-01')                                                                  # Parent Satisfaction: Number, 4,2 điểm / 5
    d.get_by_label('Achievement (Emp.)').fill('4.2')
    block = d.get_by_role('region', name='Tiến độ', exact=True)
    expect(block).to_contain_text('4,2 điểm / 5')                                                  # BR-17.1: the result itself
    expect(block.get_by_role('progressbar')).to_have_attribute('aria-valuetext', '4,2 điểm / 5')
    expect(block.get_by_role('progressbar')).to_have_attribute('aria-valuenow', '100')            # 4,2 of a 4,2 target: reached knob
    expect(block.get_by_role('progressbar')).to_have_attribute('aria-valuemax', '200')
    expect(block.get_by_test_id('progress-target-tick')).to_have_attribute('data-reached', 'true')
    expect(block.get_by_test_id('progress-overflow')).to_have_count(0)
    expect(block.get_by_text('Vượt mục tiêu')).to_have_count(0)
    expect(block.locator('h4 + div')).not_to_contain_text('%')                                    # figure has no % (bar axis has "150%+")
    expect(block).not_to_contain_text('4,2%')
    expect(block).to_contain_text('Tính theo')
    expect(block).to_contain_text('So với target')
    expect(d).not_to_contain_text('Progress')                                                    # one word in the drawer (B8)
    expect(d.get_by_role('region', name='Tự đánh giá', exact=True)).to_contain_text('Tự nhận xét')             # B9
    kra = d.locator('h3 > button[aria-expanded]').first
    kra.click()
    expect(d).to_contain_text('Mô tả KRA')                                                         # B7: always there, "—" when empty
    kra_of = next(k for k in call('GET', '/api/goal-sheets/GS-2026-022/mid-year', token('EMP-022'))['kras']
                  if any(p['kpi_code'] == 'COM-01' for p in k['kpis']))
    expect(d).to_contain_text(kra_of['kra_description'])                                          # E3 (bản 24): the sheet's Mô tả, not "—"


@pytest.mark.ts('TS-09.1')
def test_comment_box_holds_its_tools_and_send_sits_outside(page: Page, login):
    scenario('S-MY2026')
    login('EMP-022', '/my-review')
    d = open_kpi(page, 'ACA-01')
    d.get_by_role('tab', name=re.compile('^Comment')).click()
    box = d.get_by_role('textbox', name=re.compile('Comment của ACA-01'))
    frame = box.locator('xpath=..')
    expect(frame.get_by_role('button', name='Ảnh', exact=True)).to_be_visible()                    # inside the frame
    expect(frame.get_by_role('button', name='Tệp', exact=True)).to_be_visible()
    send = drawer(page).get_by_role('button', name=re.compile('^Gửi: Comment của ACA-01'))
    expect(frame.get_by_role('button', name=re.compile('^Gửi'))).to_have_count(0)                   # outside the frame
    box.fill('Em gửi thầy kế hoạch dự giờ.')
    expect(send).to_be_enabled()
    assert send.evaluate('e => getComputedStyle(e).backgroundColor') == 'rgb(190, 24, 93)'          # Rose, the main colour


@pytest.mark.ts('TS-36.1')
def test_progress_bar_shows_overflow_and_target_tick_above_100(page: Page, login):
    scenario('S-MY2026')
    login('EMP-022', '/my-review')
    d = open_kpi(page, 'COM-01')                                                                  # Number KPI, target 4.2
    block = d.get_by_role('region', name='Tiến độ', exact=True)
    bar = block.get_by_role('progressbar')
    knob = block.get_by_test_id('progress-target-tick')
    d.get_by_label('Achievement (Emp.)').fill('4.2')                                              # 100%: reached knob, no overflow, no badge
    expect(bar).to_have_attribute('aria-valuenow', '100')
    expect(bar).to_have_attribute('aria-valuemax', '200')
    expect(knob).to_be_visible()
    expect(knob).to_have_attribute('data-reached', 'true')
    expect(block.get_by_test_id('progress-overflow')).to_have_count(0)
    expect(block.get_by_text('Vượt mục tiêu')).to_have_count(0)
    d.get_by_label('Achievement (Emp.)').fill('4.8')                                              # CR-035: 4.8 / 4.2 ≈ 114.29%
    expect(bar).to_have_attribute('aria-valuenow', '114')
    expect(bar).to_have_attribute('aria-valuemax', '200')
    expect(bar).to_have_attribute('aria-valuetext', '4,8 điểm / 5')
    expect(block.get_by_test_id('progress-overflow')).to_be_visible()
    expect(knob).to_be_visible()
    expect(knob).to_have_attribute('data-reached', 'true')
    expect(block.get_by_text('Vượt mục tiêu', exact=True)).to_be_visible()
    expect(block.locator('[role="progressbar"] + div[aria-hidden]')).to_contain_text('100%')
    knob.hover()
    expect(block.get_by_text('Mục tiêu · 4,2 điểm / 5', exact=True)).to_be_visible()
