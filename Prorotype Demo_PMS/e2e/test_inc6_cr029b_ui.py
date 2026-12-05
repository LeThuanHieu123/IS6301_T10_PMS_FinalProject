"""CR-029 vòng 2 E2E (decision 0032 E1, E2), only what the page shows:
- E1 as round 3 set it (decision 0032 F, "back về style trước đó với cường độ màu cần mạnh / đậm hơn"): the block
  "Mức tổng Mid-Year" is a light Indigo tint (not white, not solid) in a solid Indigo frame of 2 px, the title bold Indigo,
  the level big (≥ 36 px) in Indigo, the name of the level on a chip with an Indigo frame, and every text in it reads at
  ≥ 4.5 : 1 against the ground it sits on (icons ≥ 3 : 1); also while it waits for both sides; menu 6 and menu 3; 1440 and
  375 px without a sideways scroll of the page.
- E2: the notice bar "Hạn đánh giá Mid-Year" is the first thing of the Mid-Year block, above the frame of the steps and the
  card "Tiến độ đánh giá", on menu 6, menu 5 and the tab Mid-Year of menu 3; X closes it (the steps are first then) and
  "Xem hạn Mid-Year" brings it back on top."""
import pytest
from playwright.sync_api import Locator, Page, expect
from test_inc6_midyear import draft, scenario

INDIGO = 'rgb(55, 48, 163)'
NO_PAGE_SCROLL = 'document.documentElement.scrollWidth - document.documentElement.clientWidth'
MENU_3 = '/goal-setting/GS-2026-022?tab=mid-year'

# Every element of the block with its own words (and every icon): its colour painted over the ground it sits on (white, then
# the background of every ancestor from the outside in), so a tint with alpha (Indigo 10 %) is measured as seen. WCAG 2.1.
# Round 3 also gives the painted tint of the block and the colours of the title, the level and the chip frame.
READ = r'''block => {
  const paint = (...css) => {
    const c = document.createElement('canvas'); c.width = c.height = 1
    const x = c.getContext('2d', { willReadFrequently: true })
    css.forEach((s) => { x.fillStyle = s; x.fillRect(0, 0, 1, 1) })
    return [...x.getImageData(0, 0, 1, 1).data].slice(0, 3)
  }
  const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4 }
  const lum = ([r, g, b]) => 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
  const ratio = (a, b) => { const [hi, lo] = [lum(a), lum(b)].sort((p, q) => q - p); return (hi + 0.05) / (lo + 0.05) }
  const ground = (e) => {
    const out = []
    for (; e; e = e.parentElement) {
      const bg = getComputedStyle(e).backgroundColor
      if (!/(, 0\)|\/ 0\))$/.test(bg) && bg !== 'transparent') out.unshift(bg)
    }
    return ['white', ...out]
  }
  const out = []
  for (const e of [block, ...block.querySelectorAll('*')]) {
    const icon = e.tagName.toLowerCase() === 'svg'
    if (!icon && ![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue
    const g = ground(e)
    out.push({ text: icon ? 'icon' : e.textContent.trim().slice(0, 40), icon, ratio: ratio(paint(...g, getComputedStyle(e).color), paint(...g)) })
  }
  const s = getComputedStyle(block), tint = paint(...ground(block))
  const sizes = [...block.querySelectorAll('*')].map((e) => [parseFloat(getComputedStyle(e).fontSize), e])
  const [big, level] = sizes.reduce((a, b) => (b[0] > a[0] ? b : a))
  const chip = level.nextElementSibling, color = (e) => e && getComputedStyle(e).color
  return { tint, light: lum(tint), white: tint.every((v) => v === 255), border: s.borderTopWidth, borderColor: s.borderTopColor,
           title: color(block.querySelector('h4')), titleWeight: getComputedStyle(block.querySelector('h4')).fontWeight,
           big, level: color(level), chipBorder: chip && getComputedStyle(chip).borderTopColor, out }
}'''

# The parts of the top of the block, in the order of the page (the bar and the frames are children of one box).
ORDER = '''bar => {
  const head = bar.parentElement, at = (n) => head.querySelector(`:scope > section[aria-label="${n}"]`)
  const steps = at('Tiến trình Mid-Year'), card = at('Tiến độ đánh giá')
  const after = (a, b) => !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING)
  return { first: head.firstElementChild === bar, steps: !!steps && after(bar, steps), card: card ? after(steps, card) : null }
}'''


def total_block(page: Page) -> Locator:
    page.get_by_role('tab', name='Tổng kết').click()
    return page.get_by_role('region', name='Kết quả Mid-Year', exact=True).get_by_role('region', name='Mức tổng Mid-Year')


def readable(block: Locator) -> dict:
    """The measures of the block; fails with the words that read too weak."""
    r = block.evaluate(READ)
    weak = [x for x in r['out'] if x['ratio'] < (3 if x['icon'] else 4.5)]
    assert not weak, weak
    assert r['borderColor'] == INDIGO and r['border'] == '2px'                     # solid Indigo frame
    assert not r['white'] and r['light'] > 0.6, r['tint']                          # a light Indigo tint (≈ 0.77), not white, not solid (0.06)
    assert r['title'] == INDIGO and int(r['titleWeight']) >= 700                   # bold Indigo title
    return r


@pytest.mark.br('BR-47.4')
@pytest.mark.parametrize('width', [1440, 375])
def test_total_level_block_is_a_strong_indigo_frame_and_every_text_reads_well(page: Page, login, width: int):
    page.set_viewport_size({'width': width, 'height': 900})
    scenario('S-MYCLOSE2026')                                         # both sides submitted: 3A "Đạt kỳ vọng"
    login('EMP-022', '/my-review')
    block = total_block(page)
    expect(block).to_contain_text('Đạt kỳ vọng')
    r = readable(block)
    assert r['big'] >= 36 and r['level'] == INDIGO and r['chipBorder'] == INDIGO   # big Indigo level, chip framed in Indigo
    texts = ' | '.join(x['text'] for x in r['out'])
    for part in ('Mức tổng Mid-Year', '3A', 'Đạt kỳ vọng', 'Tỷ lệ', 'Chỉ để tham khảo'):
        assert part in texts, texts                                  # each part was measured, none left out
    assert any(x['icon'] for x in r['out'])                          # the icon of the note too
    assert page.evaluate(NO_PAGE_SCROLL) <= 0
    login('EMP-027', MENU_3)                                         # menu 3, Campus HR C01: the same block
    block = total_block(page)
    expect(block).to_contain_text('Đạt kỳ vọng')
    readable(block)
    assert page.evaluate(NO_PAGE_SCROLL) <= 0


@pytest.mark.br('BR-36.7', 'BR-47.3')
def test_waiting_block_reads_well_too(page: Page, login):
    scenario('S-MY2026')
    draft('GS-2026-022', 'EMP-022', 'Employee')                       # not submitted: the block waits
    login('EMP-022', '/my-review')
    block = total_block(page)
    expect(block).to_contain_text('Có kết quả khi cả hai bên đã Submit')
    readable(block)


@pytest.mark.ts('TS-36.1')
@pytest.mark.parametrize('who, path', [('EMP-022', '/my-review'), ('EMP-020', '/team-review/GS-2026-022'), ('EMP-027', MENU_3)],
                         ids=['menu6', 'menu5', 'menu3'])
def test_deadline_bar_is_the_top_of_the_block(page: Page, login, who: str, path: str):
    scenario('S-MY2026')                                              # 01/07/2026: the Mid-Year window is open
    login(who, path)
    bar = page.get_by_role('status').filter(has_text='Hạn đánh giá Mid-Year')
    steps = page.get_by_role('region', name='Tiến trình Mid-Year')
    expect(bar).to_be_visible()
    o = bar.evaluate(ORDER)
    assert o['first'] and o['steps'] and o['card'] is not False, o    # bar → steps → (progress card, when the reader rates)
    assert bar.bounding_box()['y'] < steps.bounding_box()['y']
    if who == 'EMP-022':
        assert o['card'] is True                                       # the employee rates: the progress card is there, under the steps
    bar.get_by_role('button', name='Đóng').click()
    expect(bar).to_have_count(0)
    assert steps.evaluate('s => s.parentElement.firstElementChild === s')   # closed: the steps are first
    page.get_by_role('button', name='Xem hạn Mid-Year').click()       # same job as before: it comes back, on top again
    expect(bar).to_be_visible()
    assert bar.evaluate(ORDER)['first']
    page.set_viewport_size({'width': 375, 'height': 812})
    assert bar.bounding_box()['y'] < steps.bounding_box()['y']
    assert page.evaluate(NO_PAGE_SCROLL) <= 0
