"""CR-018 E2E (plan section 8, rule 5): main path of TS-38 (Cơ sở áp dụng) and TS-39 (tab Yêu cầu sửa đổi, page of a
request with the changes marked). Other branches are API tests in backend/tests/test_inc3_cr018_*.py and test_inc4_cr018_*.py. Starting states come
from reset-demo and scenarios S-CYC2026 / S-REQ2026 (real service calls)."""
import re

import pytest
from conftest import api, menu, token
from playwright.sync_api import Page, expect

CHR_004, CHR_011 = 'EMP-004', 'EMP-011'
CAHR_C01, CAHR_C02, CAHR_C04 = 'EMP-027', 'EMP-041', 'EMP-060'


@pytest.mark.ts('TS-38.2')
def test_ts38_template_for_c01_c03_only(page: Page, login):
    api('/api/demo/scenarios/S-CYC2026', {}, token(CHR_004))     # v19 (decision 0022 B2): campus rows live in a running cycle
    login(CHR_004, '/library/templates/TPL-DRAFT')
    menu(page, 'TPL-DRAFT', 'Sửa')
    drawer = page.get_by_role('dialog')
    expect(drawer.locator('#te-campus')).to_contain_text('C01')                     # Template_Library v18: C01, C03
    drawer.locator('#te-kra-KRA-07').fill('90')                                    # 90 + 10 = 100%
    drawer.get_by_role('button', name='Lưu template').click()
    expect(page.get_by_text('Đã lưu TPL-DRAFT')).to_be_visible()
    page.get_by_role('button', name='Publish').click()
    box = page.get_by_role('dialog')
    expect(box).to_contain_text('Cơ sở áp dụng (C01, C03)')
    box.get_by_role('button', name='Publish').click()
    page.get_by_role('tab', name=re.compile('^Campus')).click()
    rows = page.locator('table[aria-label="Campus dùng template"] tbody tr')
    expect(rows).to_have_count(2)
    login(CAHR_C02, '/library/templates')
    expect(page.get_by_text('TPL-DRAFT')).to_have_count(0)
    login(CAHR_C01, '/library/templates')
    expect(page.get_by_text('TPL-DRAFT')).to_be_visible()


@pytest.mark.ts('TS-39.1')
def test_ts39_1_tab_requests_and_request_page(page: Page, login):
    api('/api/demo/scenarios/S-REQ2026', {}, token(CHR_004))                      # 25/04/2026: REQ-005 of C03 waiting
    login(CHR_011, '/library/templates')
    tab = page.get_by_role('tab', name=re.compile('^Yêu cầu sửa đổi'))
    expect(tab).to_contain_text('1')                                               # templates waiting, not requests
    tab.click()
    expect(page.get_by_role('tabpanel').get_by_role('link', name='Teacher Template', exact=True)).to_be_visible()
    page.get_by_role('link', name='REQ-005').click()
    expect(page.get_by_role('heading', name='Yêu cầu sửa đổi: Teacher Template')).to_be_visible()
    expect(page.get_by_role('tab', name=re.compile('^KRA & KPI'))).to_contain_text('có thay đổi')
    page.get_by_role('tab', name=re.compile('^KRA & KPI')).click()
    card = page.locator('li', has_text='New Academic Initiatives')                # ACA-05, added by C03
    expect(card.get_by_text('Có thay đổi').first).to_be_visible()
    expect(card.get_by_text('New (đề xuất)')).to_be_visible()
    expect(page.get_by_role('button', name='Duyệt')).to_be_visible()
    login(CAHR_C04, '/library/templates?tab=requests')
    expect(page.get_by_role('link', name='REQ-003')).to_be_visible()
    expect(page.get_by_role('link', name='REQ-005')).to_have_count(0)
