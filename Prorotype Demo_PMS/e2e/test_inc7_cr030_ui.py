"""CR-030 E2E (decision 0033 B0 - B2, B4, C1 - C3; BR-47.5): INC-7 aligned with INC-6 on menus 6 and 5.
- One deadline bar on top of the tab shown (Mid-Year or Year-End), one thing per line, in every case: cycle running or of
  2025, tab Mid-Year after the cycle moved to Year-End; Year-End ends with the Self : L1 weights of the cycle's policy; the
  icon button "Xem hạn …" right of the switch opens it again. CR-031 (decision 0034 B3): the lines "đã khóa" end the bar,
  each with a lock; no other status line stays under it.
- Year-End: "Trao đổi với HR" / Submit in the page title row, KPI / Tổng kết as StatusTabs, the level result block.
- BR-47.5: the Year-End Submit needs the five nhận xét tổng kết, counted in "nhận xét"."""
import re

import pytest
from conftest import token
from playwright.sync_api import Page, expect
from test_inc6_midyear import call, scenario, submit
from test_inc7_l1_yearend import GS
from test_inc7_self_yearend import draft_year_end

W26 = 'Tỷ lệ tính điểm Year-End: Tự đánh giá 30% · L1 70% (Appraisal Policy của chu kỳ)'
W25 = 'Tỷ lệ tính điểm Year-End: Tự đánh giá 20% · L1 80% (Appraisal Policy của chu kỳ)'
MY26 = ['Tự đánh giá: trước 20/06/2026 (hạn để nhắc)', 'L1 đánh giá: trước 15/07/2026 (hạn để nhắc)', 'Submit được tới hết 31/07/2026']
LOCK_MY26 = ['Mid-Year đã đóng ngày 31/07/2026: đánh giá đã khóa', 'Comment đã khóa từ 01/10/2026 (mở Year-End): chỉ xem']
LOCK_YE26 = ['Tự đánh giá Year-End đã đóng ngày 31/10/2026']
# (who, page, tab, title of the bar, its date lines, its lock lines in order; CR-031 B3)
CASES = [
    ('EMP-022', '/my-review', 'Year-End', 'Hạn tự đánh giá Year-End',
     ['Tự đánh giá: Submit được tới hết 31/10/2026', 'L1 đánh giá: trước 30/11/2026',
      'Quá hạn mà chưa Submit: phần tự đánh giá tính 5B (BR-34.2)', W26], LOCK_YE26),
    ('EMP-022', '/my-review', 'Mid-Year', 'Hạn đánh giá Mid-Year', MY26, LOCK_MY26),
    ('EMP-020', f'/team-review/{GS}', 'Year-End', 'Hạn đánh giá Year-End',
     ['L1 đánh giá: trước 30/11/2026 (hạn để nhắc)', 'Submit được tới hết 15/12/2026',
      'Quá hạn tối đa mà chưa Submit: goal sheet thiếu L1 rating, không vào chuẩn hóa (BR-44.3)', W26], LOCK_YE26),
    ('EMP-020', f'/team-review/{GS}', 'Mid-Year', 'Hạn đánh giá Mid-Year', MY26, LOCK_MY26),
    ('EMP-022', '/my-review?cycle=CYC-2025', 'Year-End', 'Hạn tự đánh giá Year-End', [W25],
     ['Tự đánh giá Year-End đã đóng ngày 31/10/2025', 'Đánh giá Year-End của L1 đã đóng sau']),
    ('EMP-022', '/my-review?cycle=CYC-2025', 'Mid-Year', 'Hạn đánh giá Mid-Year', ['Submit được tới hết 31/07/2025'],
     ['Mid-Year đã đóng ngày 31/07/2025: đánh giá đã khóa', 'Comment đã khóa từ']),
]


def _check_bar(page: Page, tab: str, title: str, lines: list[str], locks: list[str]) -> None:
    page.get_by_role('tab', name=tab, exact=True).click()
    main = page.locator('main')
    bar = main.get_by_role('status').filter(has_text=title)
    expect(bar).to_be_visible()
    for line in lines:
        expect(bar.locator('p').filter(has_text=line)).to_have_count(1)                # each thing on its own line (B2)
    expect(bar.locator('p')).to_have_count(1 + (4 if tab == 'Year-End' else 3) + len(locks))   # title + lines, nothing joined
    lock = bar.locator('p[data-kind=lock]')
    expect(lock).to_have_count(len(locks))
    for i, text in enumerate(locks):                                                    # the locked lines last, each with a lock
        expect(lock.nth(i)).to_contain_text(text)
        expect(lock.nth(i).locator('svg')).to_have_count(1)
    expect(main.get_by_text('Tỷ lệ tính điểm Year-End')).to_have_count(1 if tab == 'Year-End' else 0)   # only in the bar
    steps = main.get_by_role('region', name=f'Tiến trình {tab}')
    assert bar.bounding_box()['y'] < steps.bounding_box()['y']                          # on top, above the steps
    expect(main.locator('p[role=status]')).to_have_count(0)                             # no status strip under it (CR-031 B0)
    bar.get_by_role('button', name='Đóng').click()
    expect(bar).to_have_count(0)
    again = page.locator('[data-slot=phase-aside]').get_by_role('button', name=f'Xem hạn {tab}')   # right of the switch (B1)
    expect(again).to_be_visible()
    again.click()
    expect(bar).to_be_visible()


@pytest.mark.ts('TS-10.2')
def test_one_deadline_bar_and_one_button_in_every_case(page: Page, login):
    scenario('S-YE2026L1')                                       # 05/11/2026: Year-End running, the 2025 cycle Closed
    for emp, path, tab, title, lines, locks in CASES:
        login(emp, path)
        _check_bar(page, tab, title, lines, locks)


@pytest.mark.ts('TS-10.2')
def test_year_end_buttons_in_the_title_row_and_tabs_like_mid_year(page: Page, login):
    scenario('S-YE2026L1')
    login('EMP-020', f'/team-review/{GS}')
    head = page.locator('[data-slot=header-actions]')
    expect(head.get_by_role('button', name=re.compile('^Trao đổi với HR'))).to_be_visible()
    expect(head.get_by_role('button', name='Submit đánh giá Year-End')).to_be_visible()
    block = page.locator('[data-slot=tabs-content][data-state=active]')
    expect(block.get_by_role('button', name='Submit đánh giá Year-End')).to_have_count(0)      # not inside the block any more
    ye = page.get_by_role('tablist', name='Nội dung Year-End').get_by_role('tab', name=re.compile('^KPI'))
    expect(ye).to_have_attribute('aria-selected', 'true')
    ye_class = ye.get_attribute('class')
    page.get_by_role('tab', name='Mid-Year', exact=True).click()
    my = page.get_by_role('tablist', name='Nội dung Mid-Year').get_by_role('tab', name=re.compile('^KPI'))
    assert my.get_attribute('class') == ye_class                                       # the same StatusTabs row
    expect(head.get_by_role('button', name=re.compile('^Comment'))).to_be_visible()     # Mid-Year puts its own buttons there


@pytest.mark.ts('TS-11.1')
def test_year_end_result_block_before_and_after_publish(page: Page, login):
    scenario('S-YELATE2026')                                     # 16/12/2026: EMP-020 submitted GS-2026-022 (7.758 → 2A)
    r = call('GET', f'/api/goal-sheets/{GS}/year-end', token('EMP-020'))['result']
    login('EMP-020', f'/team-review/{GS}')
    page.get_by_role('tab', name=re.compile('^Tổng kết')).click()
    res = page.get_by_role('region', name='Kết quả Year-End')
    expect(res.get_by_role('table', name='Kết quả Year-End theo KRA').locator('tbody tr')).to_have_count(len(r['kras']))
    score = res.get_by_role('group', name='Điểm tổng')                                  # CR-031 B4: totals, then the final rating
    expect(score).to_contain_text('7.7580')
    expect(score).to_contain_text('2A')
    card = res.get_by_role('region', name='Final rating')
    expect(card).to_contain_text('Có sau khi chuẩn hóa và công bố')
    assert score.bounding_box()['y'] < card.bounding_box()['y']
    login('EMP-022', '/my-review')
    page.get_by_role('tab', name=re.compile('^Tổng kết')).click()
    expect(page.get_by_role('region', name='Final rating')).to_contain_text('Hiện sau khi công bố')
    expect(page.get_by_role('group', name='Điểm tổng')).to_have_count(0)
    scenario('S-PUB2026')                                        # 21/12/2026: every pool published
    final = call('GET', f'/api/goal-sheets/{GS}/year-end', token('EMP-022'))['final']['level']
    page.reload()
    page.get_by_role('tab', name=re.compile('^Tổng kết')).click()
    expect(page.get_by_role('region', name='Final rating')).to_contain_text(final)


@pytest.mark.ts('TS-10.1')
def test_br47_5_year_end_submit_needs_the_five_nhan_xet(page: Page, login):
    scenario('S-YE2026')                                         # 15/10/2026: EMP-022 has not self-rated yet
    draft_year_end('EMP-022', GS)
    login('EMP-022', '/my-review')
    card = page.get_by_role('region', name='Tiến độ đánh giá')
    expect(card).to_contain_text('Nhận xét tổng kết')
    expect(card).to_contain_text('Còn 5 nhận xét bắt buộc chưa điền')
    submit(page, 'Submit tự đánh giá Year-End')
    expect(page.get_by_text('Chưa Submit được: 5 nhận xét tổng kết cần bổ sung')).to_be_visible()
    expect(page.get_by_role('tab', name=re.compile('^Tổng kết'))).to_have_attribute('aria-selected', 'true')
    expect(page.get_by_text('Nhập "Kế hoạch năm tới" trước khi Submit')).to_be_visible()
    side = page.get_by_role('region', name='Tự đánh giá', exact=True)
    expect(side).to_contain_text('Đã điền 0 / 5 nhận xét')
    for label in ('Thành tích nổi bật', 'Điểm mạnh', 'Khó khăn gặp phải', 'Cần cải thiện', 'Kế hoạch năm tới'):
        box = page.get_by_label(label)
        expect(box).to_have_attribute('required', '')                                   # marked required like Mid-Year
        box.fill(f'{label} của năm.')
    side.get_by_role('button', name='Lưu', exact=True).click()
    expect(card).to_contain_text('Đã điền đủ Nhận xét tổng kết')
    submit(page, 'Submit tự đánh giá Year-End')
    expect(page.locator('main').get_by_text('Year-End Self Rated', exact=True).first).to_be_visible()
    expect(side).to_contain_text('Đã điền 5 / 5 nhận xét')
