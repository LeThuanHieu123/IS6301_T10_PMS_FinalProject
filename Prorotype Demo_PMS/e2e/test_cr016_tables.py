"""CR-016 E2E (decision 0016 B1 - B4): the last column is "Thao tác" (switch, then ⋮) and comes right after Status;
short values and column titles stay on one line; a table wider than its frame scrolls inside the frame with `#`, the
name and "Thao tác" kept in view, and a row opened under a row stays as wide as the frame."""
from playwright.sync_api import Page, expect

CHR = 'EMP-004'           # Corporate HR, Phạm Đức Long

HEADS = """(label) => {
  const t = document.querySelector(`table[aria-label="${label}"]`)
  return [...t.tHead.rows[0].cells].map((c) => ({ text: c.innerText.trim(), h: c.offsetHeight }))
}"""

POLICY_CELLS = """() => {
  const t = document.querySelector('table[aria-label="Danh sách policy"]')
  return [...t.tBodies[0].rows].map((r) => ({ chips: r.cells[2].querySelector('[data-chips]')?.offsetHeight ?? 0,
    ratio: r.cells[3].firstElementChild.offsetHeight, last: r.cells[r.cells.length - 1].innerText }))
}"""

SCROLL = """async (label) => {
  const t = document.querySelector(`table[aria-label="${label}"]`)
  const box = t.parentElement
  const heads = [...t.tHead.rows[0].cells]
  const lefts = () => heads.map((c) => Math.round(c.getBoundingClientRect().left))
  const before = lefts()
  box.scrollLeft = box.scrollWidth
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))
  const after = lefts()
  const frame = box.getBoundingClientRect()
  return {
    scrolls: box.scrollWidth > box.clientWidth,
    page: document.documentElement.scrollWidth - document.documentElement.clientWidth,
    kept: Object.fromEntries(heads.map((c, i) => [c.innerText.trim() || '·', before[i] === after[i]])),
    lastRight: Math.round(heads.at(-1).getBoundingClientRect().right - (frame.left + box.clientLeft + box.clientWidth)),
    edge: box.hasAttribute('data-scrolled-left'),
  }
}"""

OPEN_FITS = """(label) => {
  const t = document.querySelector(`table[aria-label="${label}"]`)
  const open = t?.querySelector('td[colspan] > div')
  return !!open && open.offsetWidth === t.parentElement.clientWidth
    && document.documentElement.scrollWidth <= document.documentElement.clientWidth
}"""


def test_policy_list_ends_with_status_then_thao_tac_and_keeps_short_values_on_one_line(page: Page, login):
    login(CHR, '/config/policy')                                          # 1440 x 900
    expect(page.get_by_role('switch', name='Bật / tắt POL-2026', exact=True)).to_be_visible()
    heads = page.evaluate(HEADS, 'Danh sách policy')
    names = [h['text'] for h in heads]
    assert names[-4:] == ['Tạo', 'Cập nhật', 'Status', 'Thao tác'] and 'Bật' not in names
    assert max(h['h'] for h in heads) <= 48                               # "Self : L1", "Campus áp dụng" on one line
    for row in page.evaluate(POLICY_CELLS):
        assert row['chips'] < 30 and row['ratio'] < 24, row               # "C01 C02 +2" and "40 : 60" on one line
    last = page.locator('table[aria-label="Danh sách policy"] tbody tr').filter(has_text='POL-2026 ·').locator('td').last
    expect(last.get_by_role('switch', name='Bật / tắt POL-2026', exact=True)).to_be_visible()   # switch and ⋮ share "Thao tác"
    expect(last.get_by_role('button', name='Thao tác: POL-2026', exact=True)).to_be_visible()
    login(CHR, '/config/notification')
    names = [h['text'] for h in page.evaluate(HEADS, 'Danh sách loại thông báo')]
    assert names[-3:] == ['Cập nhật', 'Status', 'Thao tác'] and 'Bật' not in names        # Status since CR-024 (as 8.1)
    last = page.locator('table[aria-label="Danh sách loại thông báo"] tbody tr').first.locator('td').last
    expect(last.get_by_role('switch')).to_be_visible()


def test_a_wide_table_scrolls_in_its_frame_with_the_name_and_thao_tac_kept(page: Page, login):
    page.set_viewport_size({'width': 1280, 'height': 800})               # demo laptop
    login(CHR, '/library/templates')
    expect(page.locator('table[aria-label="Danh sách template"] tbody tr').first).to_be_visible()
    m = page.evaluate(SCROLL, 'Danh sách template')
    assert m['scrolls'] and m['page'] <= 0 and m['edge'], m              # the frame scrolls, never the page
    assert m['kept']['#'] and m['kept']['Template'] and m['kept']['Thao tác'], m
    assert not m['kept']['Chức danh áp dụng'] and abs(m['lastRight']) <= 1, m
    login(CHR, '/library/kpi')                                            # KPI cards under the first KRA: frame wide
    page.wait_for_function(OPEN_FITS, arg='Danh sách KRA')
    login(CHR, '/library/templates/TPL-AST')
    page.get_by_role('tab', name='KRA & KPI').click()
    page.wait_for_function(OPEN_FITS, arg='KRA của template')


def test_every_list_ends_with_tao_cap_nhat_status_thao_tac(page: Page, login):
    """Review CR-016 F4: the order of decision 0016 B2 on 2.1, 2.2, 8.2, 8.3 too (8.1, 8.4 in the first test)."""
    for path, label in (('/library/kpi', 'Danh sách KRA'), ('/library/templates', 'Danh sách template'),
                        ('/config/cycle', 'Danh sách chu kỳ'), ('/config/access', 'Danh sách tài khoản')):
        login(CHR, path)
        expect(page.locator(f'table[aria-label="{label}"] tbody tr').first).to_be_visible()
        names = [h['text'] for h in page.evaluate(HEADS, label)]
        assert names[-4:] == ['Tạo', 'Cập nhật', 'Status', 'Thao tác'], (path, names)
