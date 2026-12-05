"""INC-4 E2E (plan section 8, rule 5): main path of TS-06.2, TS-07.1, TS-24.1, TS-26.1 on menu 2.2 with the accounts of
sheet Local_Config_CR. Other branches are API tests in backend/tests/test_inc4_*.py. Starting states come from the
scenarios S-TPL2026 / S-REQ2026 (real service calls), never from writes into the database. Forms in a drawer, confirm
boxes small (CR-013); header actions of the bản campus in the ⋮ menu."""
import json
import re
import urllib.request

import pytest
from conftest import API, api, menu, token
from playwright.sync_api import Page, expect

CHR_004, CHR_011, CHR_012 = 'EMP-004', 'EMP-011', 'EMP-012'
CAHR_C01, CAHR_C02, CAHR_C04 = 'EMP-027', 'EMP-041', 'EMP-060'


def scenario(code: str) -> None:
    api(f'/api/demo/scenarios/{code}', {}, token(CHR_004))


def call(method: str, path: str, tok: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Content-Type': 'application/json', 'Authorization': f'Bearer {tok}'})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def tch_v2() -> None:
    """Corporate HR revokes TPL-TCH (if Published), edits the 1A description of ACA-02, publishes v2 (TS-24.3)."""
    tok = token(CHR_004)
    d = call('GET', '/api/templates/TPL-TCH', tok)
    if d['template_status'] == 'Published':
        d = call('POST', '/api/templates/TPL-TCH/revoke', tok, {'revision': d['revision'], 'reason': 'Sửa ACA-02'})
    p = next(p for k in d['kras'] for p in k['kpis'] if p['kpi_code'] == 'ACA-02')
    lv = [{'level_code': x['level_code'], 'enabled': x['enabled'] == 'Y', 'range_from': x['range_from'],
           'description': x['description'] + (' (bản 2026)' if x['level_code'] == '1A' else '')} for x in p['rubric']]
    d = call('PUT', '/api/templates/TPL-TCH/rubrics/ACA-02', tok, {'revision': d['revision'], 'levels': lv})
    call('POST', '/api/templates/TPL-TCH/publish', tok, {'revision': d['revision']})


def propose(page: Page, code: str, org: str, weights: dict[str, str]) -> None:
    """Drawer "Đề xuất thay đổi": type the weights, Gửi duyệt, then the confirm box (lines worked out by the backend)."""
    page.get_by_role('button', name='Đề xuất thay đổi').click()
    drawer = page.get_by_role('dialog', name=f'Đề xuất thay đổi · {code} ({org})')
    for label, v in weights.items():
        (drawer.locator(f'#te-kra-{label}') if label.startswith('KRA') else drawer.get_by_label(label, exact=True)).fill(v)
    drawer.get_by_role('button', name='Gửi duyệt').click()


def badge(page: Page, status: str) -> None:
    expect(page.locator('main').get_by_text(status, exact=True).first).to_be_visible()


@pytest.mark.ts('TS-06.2')
def test_ts06_2_c04_kpi_total_110_is_blocked(page: Page, login):
    scenario('S-TPL2026')
    login(CAHR_C04, '/library/templates/TPL-AST')
    propose(page, 'TPL-AST', 'C04', {'Trọng số COM-02 trong KRA-03': '60'})
    expect(page.get_by_role('alert')).to_contain_text('KRA-03 Parent & Student Engagement: tổng trọng số KPI 110%, cần 100%')
    expect(page.get_by_role('dialog', name=re.compile('^Gửi duyệt bản campus'))).to_have_count(0)
    assert api('/api/campus-requests', token=token(CHR_011))['groups'] == []   # no request, no draft (BR-41.2)


@pytest.mark.ts('TS-07.1')
def test_ts07_1_rejected_then_sent_again_and_approved(page: Page, login):
    scenario('S-TPL2026')
    login(CAHR_C04, '/library/templates/TPL-AST')
    propose(page, 'TPL-AST', 'C04', {'KRA-03': '40', 'KRA-01': '40'})
    page.get_by_role('dialog', name=re.compile('^Gửi duyệt bản campus')).get_by_role('button', name='Gửi duyệt').click()
    badge(page, 'Waiting Approval')
    login(CHR_011, '/library/templates')
    tab = page.get_by_role('tab', name=re.compile('^Yêu cầu sửa đổi'))          # CR-018: number of templates waiting, as a pill
    expect(tab).to_contain_text('1')
    tab.click()
    menu(page, 'REQ-001', 'Từ chối')
    drawer = page.get_by_role('dialog', name='Từ chối REQ-001')
    drawer.locator('#rj-reason').fill('Teaching Quality là trọng tâm của trợ giảng, không giảm dưới 50%')
    drawer.get_by_role('button', name='Từ chối yêu cầu').click()
    badge(page, 'Rejected')
    login(CAHR_C04, '/library/templates/TPL-AST')
    badge(page, 'Rejected')
    propose(page, 'TPL-AST', 'C04', {'Trọng số COM-02 trong KRA-03': '60', 'Trọng số COM-01 trong KRA-03': '40'})
    page.get_by_role('dialog', name=re.compile('^Gửi duyệt bản campus')).get_by_role('button', name='Gửi duyệt').click()
    badge(page, 'Waiting Approval')                                          # REQ-002 saved before the user changes (G4.6 F2)
    login(CHR_012, '/library/requests/REQ-002')
    page.get_by_role('button', name='Duyệt').click()
    page.get_by_role('dialog', name='Duyệt REQ-002?').get_by_role('button', name='Duyệt').click()
    badge(page, 'Approved')
    login(CAHR_C04, '/library/templates/TPL-AST')
    badge(page, 'Approved')                                                  # v19: approved waits for Apply (decision 0022 B2)
    expect(page.get_by_text(re.compile('REQ-002 đã được duyệt: bấm "Apply bản đã duyệt"'))).to_be_visible()
    page.get_by_role('button', name='Apply bản đã duyệt').click()
    box = page.get_by_role('dialog', name=re.compile('^Apply bản đã duyệt TPL-AST tại C04'))
    expect(box).to_contain_text('thành Applied')
    box.get_by_role('button', name='Apply bản đã duyệt').click()
    badge(page, 'Applied')
    expect(page.get_by_text(re.compile(r'bản đang dùng v1 \+ phần riêng \(2\)'))).to_be_visible()


@pytest.mark.ts('TS-24.1')
def test_ts24_1_revoke_while_c03_waits(page: Page, login):
    scenario('S-REQ2026')                                                    # 25/04/2026: request of C03 waiting
    login(CHR_011, '/library/templates/TPL-TCH')
    page.get_by_role('button', name='Revoke').click()
    page.locator('#rv-reason').fill('Sửa rubric ACA-02')
    page.get_by_role('dialog').get_by_role('button', name='Revoke').click()
    page.get_by_role('tab', name=re.compile('^Campus')).click()
    rows = page.locator('table[aria-label="Campus dùng template"] tbody tr')
    for org in ('C01', 'C02', 'C03', 'C04', 'C05'):                              # v18 BR-41.4: C03 too; REQ-005 Withdrawn
        expect(rows.filter(has_text=org)).to_contain_text('Revoked')
    login(CAHR_C01, '/library/templates/TPL-TCH')
    badge(page, 'Revoked')
    expect(page.get_by_text(re.compile('^Template đang Revoked: campus không sửa'))).to_be_visible()
    expect(page.get_by_role('button', name='Đề xuất thay đổi')).to_be_disabled()             # shown off with its reason (F8)


@pytest.mark.ts('TS-26.1')
def test_ts26_1_c01_and_c02_follow_v2(page: Page, login):
    scenario('S-REQ2026')
    tch_v2()
    for emp in (CAHR_C01, CAHR_C02):                                       # v19: C02 keeps its part, Applied too
        login(emp, '/library/templates/TPL-TCH')
        badge(page, 'New')
        page.get_by_role('button', name='Xem thay đổi v2').click()
        drawer = page.get_by_role('dialog', name=re.compile('^Version mới v2'))
        expect(drawer.get_by_text('Rubric ACA-02', exact=True)).to_be_visible()      # only ACA-02 changed
        expect(drawer.get_by_text('Rubric COM-01', exact=True)).to_have_count(0)
        drawer.get_by_role('button', name='Tiếp tục').click()
        box = page.get_by_role('dialog', name='Apply bản gốc v2?')
        expect(box).to_contain_text('thành Applied')
        box.get_by_role('button', name='Apply').click()
        badge(page, 'Applied')
