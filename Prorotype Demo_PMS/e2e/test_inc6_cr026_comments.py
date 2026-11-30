"""CR-026 E2E, the comments (decision 0028 B5): the three tiers of replies and the fourth reply that says whom it answers
(BR-16.5, TS-09.2), the lines that join the tiers, and the files that go with a comment: a picture shown small, a file
downloaded, a .zip / a file over 5 MB / a sixth file refused with the reason (BR-16.7, TS-09.4). The rules and the edge cases
are API tests in backend/tests/test_inc6_cr026_*.py; here only what is seen and done on the page."""
import base64
import re
from itertools import pairwise

import pytest
from conftest import token
from inc6_comments import newest_id, say, walk
from playwright.sync_api import Locator, Page, expect
from test_inc6_midyear import call, clock, open_kpi, scenario

PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')
BOX = 'Comment của ACA-01'
NGHIA, HUY = 'Phan Trọng Nghĩa', 'Hoàng Gia Huy'          # EMP-039 and her L1 EMP-037 in S-REQ2026


def talk(page: Page, login, who: str, path: str) -> Locator:
    """Sign in as `who`, open ACA-01 and its tab Comment: the drawer."""
    login(who, path)
    d = open_kpi(page, 'ACA-01')
    d.get_by_role('tab', name=re.compile('^Comment')).click()
    return d


def aca_comments(emp: str) -> list[dict]:
    b = call('GET', '/api/goal-sheets/GS-2026-039/mid-year', token(emp))
    return next(p for k in b['kras'] for p in k['kpis'] if p['kpi_code'] == 'ACA-01')['comments']


def pick(d: Locator, kind: str, *files: dict) -> None:
    """Choose files in the box of the comment: kind 'ảnh' (the button Ảnh) or 'tệp' (the button Tệp)."""
    d.locator(f'input[type=file][aria-label="Chọn {kind}: {BOX}"]').set_input_files(list(files))


@pytest.mark.br('BR-16.5')
@pytest.mark.ts('TS-09.2')
def test_three_tiers_and_the_fourth_reply_says_whom_it_answers(page: Page, login):
    scenario('S-REQ2026')
    clock('2026-06-10')
    texts = ['Điểm dự giờ còn dưới chuẩn.', 'Dạ em đã đăng ký dự giờ lại.', 'Thầy sẽ dự giờ ngày 20/06.', 'Em chuẩn bị giáo án ngày 19/06.']
    parent = None
    for text, who in zip(texts, ('EMP-037', 'EMP-039', 'EMP-037', 'EMP-039'), strict=True):          # a comment and three tiers of replies
        parent = newest_id(say(who, 'GS-2026-039', text, 'ACA-01', parent))
    d = talk(page, login, 'EMP-037', '/team-review/GS-2026-039')
    d.get_by_role('button', name=f'Trả lời {NGHIA}').last.click()                       # under the tier-3 reply, written last
    expect(d).to_contain_text(f'Đang trả lời {NGHIA}')
    d.get_by_role('textbox', name=f'Trả lời {NGHIA}').fill('Được, thầy đến sớm 10 phút.')
    d.get_by_role('button', name=f'Gửi: Trả lời {NGHIA}').click()
    expect(d.get_by_text('Được, thầy đến sớm 10 phút.')).to_be_visible()
    expect(d.get_by_text(f'trả lời {NGHIA}', exact=True)).to_have_count(1)                # the small line over the text
    new = next(c for c in walk(aca_comments('EMP-037')) if c['content'].startswith('Được'))
    assert new['depth'] == 3 and new['reply_to_name'] == NGHIA                            # stays on tier 3, same parent as the one answered
    assert d.get_by_role('tabpanel').evaluate('el => el.scrollWidth <= el.clientWidth + 1')   # four tiers still fit: no sideways scroll
    x = [d.get_by_text(t, exact=True).bounding_box()['x'] for t in [*texts, 'Được, thầy đến sớm 10 phút.']]
    assert [round(b - a) for a, b in pairwise(x)] == [40, 40, 40, 0]                    # 40 px a tier, the 4th reply on tier 3


@pytest.mark.br('BR-16.5')
@pytest.mark.ts('TS-09.2')
def test_lines_join_the_tiers(page: Page, login):
    scenario('S-REQ2026')
    clock('2026-06-10')
    parent = None
    for i, who in enumerate(('EMP-037', 'EMP-039', 'EMP-037')):
        parent = newest_id(say(who, 'GS-2026-039', f'Câu số {i + 1}', 'ACA-01', parent))
    d = talk(page, login, 'EMP-039', '/my-review')
    expect(d.get_by_text('Câu số 3')).to_be_visible()
    got = d.get_by_role('list', name='Comment').evaluate("""list => {
        const items = [...list.querySelectorAll('li')]
        const elbow = (li) => {
          const s = getComputedStyle(li, '::before')
          return [parseFloat(s.borderLeftWidth), li.getBoundingClientRect().left + parseFloat(s.left)]
        }
        // the line under the avatar (the avatar is the first span)
        const drawn = (li) => li.querySelector(':scope > div > .flex-col > span:last-child')
        return {
          elbows: items.map((li) => elbow(li)[0]),
          under: items.slice(0, 2).map((li, i) => [drawn(li).getBoundingClientRect().left, elbow(items[i + 1])[1]]),
        }
    }""")
    assert got['elbows'] == [0, 2, 2]                                                       # a curve of 2 px into each reply
    for line_x, elbow_x in got['under']:
        assert abs(line_x - elbow_x) <= 1                                                   # the curve starts on the line of its parent


@pytest.mark.br('BR-16.7')
@pytest.mark.ts('TS-09.4')
def test_comment_with_a_picture_and_a_file(page: Page, login):
    scenario('S-REQ2026')
    clock('2026-06-10')
    d = talk(page, login, 'EMP-039', '/my-review')
    pick(d, 'ảnh', {'name': 'phieu_du_gio.png', 'mimeType': 'image/png', 'buffer': PNG})
    pick(d, 'tệp', {'name': 'bien_ban.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF-1.4 bien ban'})
    expect(d).to_contain_text('2/5 file')
    d.get_by_role('textbox', name=BOX).fill('Em gửi phiếu dự giờ và biên bản.')
    d.get_by_role('button', name=f'Gửi: {BOX}').click()
    shown = d.get_by_role('list', name='Comment').get_by_role('img', name='phieu_du_gio.png')
    expect(shown).to_have_js_property('naturalWidth', 1)                                  # the small picture loaded (fetch with the token)
    expect(d).not_to_contain_text('2/5 file')                                              # sent: the box is empty again
    with page.expect_download() as got:
        d.get_by_role('button', name=re.compile('^bien_ban.pdf')).click()
    assert got.value.suggested_filename == 'bien_ban.pdf'
    with open(got.value.path(), 'rb') as f:
        assert f.read() == b'%PDF-1.4 bien ban'
    shown.click()                                                                           # a click opens the picture big in a dialog
    big = page.get_by_role('dialog', name='phieu_du_gio.png')
    expect(big.get_by_role('img')).to_be_visible()
    page.keyboard.press('Escape')
    expect(big).to_have_count(0)
    sent = next(c for c in aca_comments('EMP-039') if c['content'].startswith('Em gửi'))
    assert [(a['file_name'], a['is_image']) for a in sent['attachments']] == [('phieu_du_gio.png', True), ('bien_ban.pdf', False)]


@pytest.mark.br('BR-16.7')
@pytest.mark.ts('TS-09.4')
def test_wrong_files_are_refused_with_the_reason(page: Page, login):
    scenario('S-REQ2026')
    clock('2026-06-10')
    d = talk(page, login, 'EMP-039', '/my-review')
    pick(d, 'tệp', {'name': 'luu_tru.zip', 'mimeType': 'application/zip', 'buffer': b'PK'})
    expect(d.get_by_role('alert').filter(has_text='luu_tru.zip')).to_contain_text('chỉ nhận PDF, Word, Excel, PowerPoint, ảnh JPG / PNG')
    pick(d, 'tệp', {'name': 'bang_diem.pdf', 'mimeType': 'application/pdf', 'buffer': b'0' * (5 * 1024 * 1024 + 1)})
    expect(d.get_by_role('alert').filter(has_text='bang_diem.pdf')).to_contain_text('file quá 5 MB')
    pick(d, 'ảnh', {'name': 'bao_cao.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF'})
    expect(d.get_by_role('alert').filter(has_text='bao_cao.pdf')).to_contain_text('chỉ nhận ảnh JPG / PNG')       # the button Ảnh takes pictures only
    expect(d).not_to_contain_text('1/5 file')                                               # none of the three was added
    expect(d.get_by_role('button', name=f'Gửi: {BOX}')).to_be_disabled()                    # no text and no file: nothing to send
    pick(d, 'tệp', *[{'name': f'file_{i}.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF'} for i in range(1, 7)])
    expect(d).to_contain_text('5/5 file')
    expect(d.get_by_role('alert').filter(has_text='file_6.pdf')).to_contain_text('mỗi comment tối đa 5 file')
    d.get_by_role('button', name='Bỏ file_1.pdf').click()                                    # × takes one out before sending
    expect(d).to_contain_text('4/5 file')
    assert aca_comments('EMP-039') == []                                                    # nothing was sent: no comment saved
