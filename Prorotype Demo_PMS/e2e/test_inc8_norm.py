"""INC-8 E2E (plan section 8, rule 5; brief INC-08 "INC-8" AC-n10): main path of menu 4 with Corporate HR EMP-004 on the real
pools of S-YELATE2026 (16/12/2026): pool C01 shows its suggestion −15% (TS-13.1), the bell curve and the level cards; the pool
level −15% with a reason (TS-14.1 first round) puts EMP-022 at 2B; publish C01; then EMP-022 reads his result at menu 6
(TS-28.2): 2B with the note, never 7.758 nor −15%. Other branches are API tests in backend/tests/test_inc8_*.py.
CR-033 (decision 0035): the screen says "campus", the first tab is "Bảng chuẩn hóa", Publish asks in its confirm box."""
import re

import pytest
from playwright.sync_api import Page, expect
from test_inc6_midyear import scenario


@pytest.mark.ts('TS-13.1', 'TS-14.1', 'TS-28.2')
def test_corporate_hr_normalizes_and_publishes_c01_then_the_employee_reads_2b(page: Page, login):
    scenario('S-YELATE2026')
    login('EMP-004', '/normalization')
    main = page.locator('main')
    expect(main.get_by_role('heading', name='Normalization')).to_be_visible()
    expect(main.get_by_role('combobox', name='Campus')).to_contain_text('C01 · ')
    expect(main).to_contain_text('Mức gợi ý')
    expect(main).to_contain_text('−15%')
    expect(main).to_contain_text('Điểm TB campus 6.5812')
    expect(page.get_by_role('region', name='Bell curve của campus')).to_be_visible()
    expect(page.get_by_role('group', name='Lọc nhân viên theo mức').get_by_role('button')).to_have_count(10)
    row = page.get_by_role('row').filter(has_text='EMP-022')
    expect(row).to_contain_text('7.7580')
    expect(row).to_contain_text('Pre-Normalized')

    page.get_by_role('button', name='Áp mức cho campus').click()
    drawer = page.get_by_role('dialog')
    expect(drawer).to_contain_text('Áp mức cho campus C01')
    expect(drawer.get_by_label('Mức chuẩn hóa')).to_contain_text('Scale Down 15% (gợi ý)')
    expect(drawer).to_contain_text('nhân viên đổi rating')                                     # CR-034 B8
    drawer.get_by_role('button', name='Áp mức').click()
    expect(drawer.get_by_text('Nhập lý do')).to_be_visible()                                          # BR-24.2
    drawer.get_by_label('Lý do').fill('Campus đánh giá cao hơn bell curve chuẩn')
    drawer.get_by_role('button', name='Áp mức').click()
    expect(page.get_by_text('Đã áp Scale Down 15% cho campus C01')).to_be_visible()
    row = page.get_by_role('row').filter(has_text='EMP-022')
    expect(row).to_contain_text('6.5943')
    expect(row).to_contain_text('2B')
    expect(row).to_contain_text('Theo campus')

    page.get_by_role('tab', name='Lịch sử chuẩn hóa').click()
    expect(main).to_contain_text('Campus C01')
    expect(main).to_contain_text('NL-M15')
    page.get_by_role('tab', name='Bảng chuẩn hóa').click()

    page.get_by_role('button', name='Publish').click()
    box = page.get_by_role('dialog')
    expect(box).to_contain_text('19 nhân viên đã áp mức')                                                # everybody has the level
    expect(box.get_by_label('Lý do giữ nguyên điểm')).to_have_count(0)
    box.get_by_role('button', name='Publish').click()
    expect(page.get_by_text('Đã publish campus C01')).to_be_visible()
    expect(main.get_by_text('Published', exact=True).first).to_be_visible()
    expect(page.get_by_role('button', name='Áp mức cho campus')).to_have_count(0)

    login('EMP-022', '/my-review')
    expect(page.get_by_role('tab', name='Year-End')).to_have_attribute('data-state', 'active')
    page.get_by_role('tab', name=re.compile('^Tổng kết')).click()                                     # CR-031: the result is in Tổng kết
    result = page.get_by_role('region', name='Final rating')
    expect(result).to_contain_text('2B')
    expect(result).to_contain_text('Đã điều chỉnh khi chuẩn hóa')
    expect(result).not_to_contain_text('−15%')
    expect(page.locator('main')).not_to_contain_text('7.7580')
