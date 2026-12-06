"""INC-5 E2E (plan section 8, rule 5): main path of TS-08.1, TS-27.1, TS-37.1 and the Submit path (BR-15.1) on menu 3
with the accounts of brief INC-05. Other branches are API tests in backend/tests/test_inc5_*.py and test_cr020_*.py.
Starting states come from the scenarios S-TPL2026 / S-GOAL2026 / S-REAPPLY2026 (real service calls) and calls of the API.
v19 (decision 0022): goals are given by the Apply at 2.2; menu 3 has no Apply."""
import json
import re
import urllib.request

import pytest
from conftest import API, api, token
from playwright.sync_api import Page, expect

CHR_004 = 'EMP-004'
CAHR_C01, CAHR_C03 = 'EMP-027', 'EMP-050'


def scenario(code: str) -> None:
    api(f'/api/demo/scenarios/{code}', {}, token(CHR_004))


def call(method: str, path: str, tok: str, body: dict | None = None) -> dict:
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Content-Type': 'application/json', 'Authorization': f'Bearer {tok}'})
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def redesignate(code: str, add: tuple[str, ...] = (), remove: tuple[str, ...] = ()) -> None:
    """Corporate HR changes the designations of a Published template: revoke, save, publish (TS-08 test data)."""
    tok = token(CHR_004)
    d = call('GET', f'/api/templates/{code}', tok)
    d = call('POST', f'/api/templates/{code}/revoke', tok, {'revision': d['revision'], 'reason': 'Sửa chức danh áp dụng'})
    kras = [{'kra_code': k['kra_code'], 'kra_weight': k['kra_weight'],
             'kpis': [{'kpi_code': p['kpi_code'], 'weight_in_kra': p['weight_in_kra']} for p in k['kpis']]} for k in d['kras']]
    codes = sorted((set(d['designation_codes']) | set(add)) - set(remove))
    form = {'template_name': d['template_name'], 'designation_codes': codes, 'applicable_campus_codes': d['applicable_campus_codes'],
            'kras': kras, 'revision': d['revision']}
    d = call('PUT', f'/api/templates/{code}', tok, form)
    call('POST', f'/api/templates/{code}/publish', tok, {'revision': d['revision']})


def apply_api(tok: str, code: str, org: str) -> None:
    """Campus HR presses Apply at 2.2 through the API (the steps the E2E does not click; decision 0022 B1)."""
    rev = call('GET', f'/api/templates/{code}', tok)['campus']['revision']
    call('POST', f'/api/templates/{code}/campus/{org}/apply', tok, {'mode': 'follow', 'revision': rev})


def row(page: Page, name: str):
    """The row of a person in the menu 3 list; types the name in the search box first (the table shows 10 rows a page)."""
    page.get_by_label('Tìm nhân viên').fill(name)
    return page.get_by_role('row').filter(has_text=name)


@pytest.mark.ts('TS-08.1')
def test_ts08_1_apply_at_2_2_then_reassign_the_duplicate(page: Page, login):
    """v19 (decision 0022 B1, B3): the Apply at 2.2 gives goals and warns of the duplicate; menu 3 shows the employees with
    the cards, the Campus HR ticks the row "trùng template" and gives TPL-SRT with "Giao lại template"."""
    scenario('S-TPL2026')
    redesignate('TPL-TCH', add=('DES-SRT',))
    redesignate('TPL-AST', remove=('DES-AST',))
    api('/api/demo/clock', {'date': '2026-01-14'}, token(CHR_004))
    c03 = token(CAHR_C03)
    for t in call('GET', '/api/templates', c03)['rows']:
        if t['status'] == 'New' and t['template_code'] != 'TPL-TCH':
            apply_api(c03, t['template_code'], 'C03')
    login(CAHR_C03, '/library/templates/TPL-TCH')
    page.get_by_role('button', name='Apply', exact=True).click()
    box = page.get_by_role('dialog', name=re.compile('^Apply TPL-TCH tại C03 \\(CYC-2026\\)'))
    expect(box).to_contain_text('Trùng template (Campus HR giao lại ở menu 3): 1 nhân viên')
    expect(box).to_contain_text('Chưa có template (báo Corporate HR và Campus HR): 1 nhân viên')
    box.get_by_role('button', name='Apply', exact=True).click()
    expect(page.locator('main').get_by_text('Applied', exact=True).first).to_be_visible()
    page.goto(page.url.split('/library')[0] + '/goal-setting')
    expect(page.get_by_text('Chưa giao - Trùng')).to_be_visible()
    srt = row(page, 'Dương Thị Hạnh')
    expect(srt).to_contain_text('Trùng template')
    expect(srt).to_contain_text('TPL-SRT, TPL-TCH')
    srt.get_by_role('checkbox', name='Chọn Dương Thị Hạnh').click()
    page.get_by_role('button', name=re.compile('^Giao lại template')).click()
    drawer = page.get_by_role('dialog', name='Giao lại template')
    drawer.get_by_role('combobox', name='Template').click()
    page.get_by_role('option', name='TPL-SRT').click()
    drawer.get_by_role('button', name='Giao', exact=True).click()
    expect(row(page, 'Dương Thị Hạnh')).to_contain_text('Đã giao')
    expect(row(page, 'Dương Thị Hạnh')).to_contain_text('TPL-SRT')


@pytest.mark.ts('TS-27.1')
def test_ts27_1_reapplied_goal_sheet_submit_again(page: Page, login):
    scenario('S-REAPPLY2026')
    login(CAHR_C01, '/goal-setting')
    expect(row(page, 'Từ Văn Tài')).to_contain_text('Submit lại 22/03/2026')
    login('EMP-019', '/goal-setting')
    page.locator('a[href^="/goal-setting/GS-2026-019"]').click()
    expect(page.get_by_role('status').first).to_contain_text('Goal sheet được áp lại ngày 15/03/2026 theo TPL-NAS v2 (C01, Applied)')
    expect(page.get_by_role('status').first).to_contain_text('Submit lại trước 22/03/2026')
    submit = page.get_by_role('button', name='Submit lại mục tiêu')
    expect(submit).to_be_disabled()
    expect(page.get_by_text('Mở rubric của 1 KPI còn lại trước khi Submit: OPS-01')).to_be_visible()
    page.get_by_role('button', name='Xem rubric của OPS-01').click()
    dialog = page.get_by_role('dialog', name=re.compile('^Rubric của OPS-01'))
    expect(dialog).to_contain_text('New (sau khi áp lại)')
    expect(dialog).to_contain_text('Old (trước khi áp lại)')
    page.keyboard.press('Escape')
    expect(submit).to_be_enabled()
    submit.click()
    page.get_by_role('dialog', name=re.compile('^Submit lại mục tiêu')).get_by_role('button', name='Submit lại').click()
    expect(page.locator('main').get_by_text('Goal Submitted', exact=True).first).to_be_visible()


@pytest.mark.ts('TS-37.1')
def test_ts37_1_campus_hr_list_has_no_other_campus_hr(page: Page, login):
    scenario('S-GOAL2026')
    login(CAHR_C01, '/goal-setting')
    expect(row(page, 'Quách Thị Phương')).to_contain_text('Của tôi')
    expect(page.locator('a[href^="/goal-setting/GS-2026-074"]')).to_have_count(0)
    expect(page.locator('a[href^="/goal-setting/GS-2026-075"]')).to_have_count(0)
    page.goto(page.url.replace('/goal-setting', '/goal-setting/GS-2026-075'))
    expect(page.get_by_text(re.compile('Không mở được goal sheet GS-2026-075'))).to_be_visible()


def test_employee_opens_every_rubric_then_submits(page: Page, login):
    """BR-15.1: EMP-022 (still Assigned on 01/03/2026) opens his goal sheet; Submit is off until every rubric is opened."""
    scenario('S-GOAL2026')
    login('EMP-022', '/goal-setting')
    page.locator('a[href="/goal-setting/GS-2026-022"]').click()
    submit = page.get_by_role('button', name='Submit mục tiêu')
    expect(submit).to_be_disabled()
    toggles = page.get_by_role('table', name='KRA của goal sheet').locator('button[aria-expanded="false"]')
    while toggles.count():                                           # open every KRA, then every rubric
        toggles.first.click()
    buttons = page.get_by_role('button', name=re.compile('^Xem rubric của '))
    for i in range(buttons.count()):
        buttons.nth(i).click()
        expect(page.get_by_role('dialog')).to_be_visible()
        page.keyboard.press('Escape')
    expect(page.get_by_text('11 / 11')).to_be_visible()
    expect(submit).to_be_enabled()
    submit.click()
    page.get_by_role('dialog', name=re.compile('^Submit mục tiêu')).get_by_role('button', name='Submit', exact=True).click()
    expect(page.locator('main').get_by_text('Goal Submitted', exact=True).first).to_be_visible()


@pytest.mark.req('DR-36')
def test_cr022_menu_3_selectors_cards_and_tabs(page: Page, login):
    """Decision 0024 B1, B3, B5: Corporate HR picks the campus next to the cycle (the box shows the cycle name, no title
    outside); the cards filter the list; one row of tabs Academic / Non-Academic; no column "Quan hệ"."""
    scenario('S-GOAL2026')
    login(CHR_004, '/goal-setting')
    expect(page.get_by_role('combobox', name='Chu kỳ')).to_have_text('Appraisal Year 2026')
    cards = page.get_by_role('group', name='Lọc theo kết quả giao và nộp mục tiêu')
    expect(cards.get_by_role('button', name=re.compile('^Tất cả nhân viên'))).to_contain_text('43')
    expect(cards.get_by_role('button', name=re.compile('^Không được giao'))).to_have_count(0)        # only after 31/07
    expect(page.get_by_role('columnheader', name='Quan hệ')).to_have_count(0)
    assigned = cards.get_by_role('button', name=re.compile('^Assigned'))
    assigned.click()
    expect(assigned).to_have_attribute('aria-pressed', 'true')
    expect(page.locator('main tbody tr')).to_have_count(3)                                  # EMP-022, EMP-031, EMP-032
    assigned.click()
    expect(page.locator('main tbody tr')).to_have_count(10)                                 # back to every row (page of 10)
    page.get_by_role('combobox', name='Campus').click()
    page.get_by_role('option', name=re.compile('^C02')).click()
    expect(cards.get_by_role('button', name=re.compile('^Tất cả nhân viên'))).to_contain_text('6')
    tabs = page.get_by_role('tablist', name='Nhóm chức danh')
    tabs.get_by_role('tab', name=re.compile('^Non-Academic')).click()
    expect(page.locator('main tbody tr')).to_have_count(2)                                  # the 2 Campus HR of C02
