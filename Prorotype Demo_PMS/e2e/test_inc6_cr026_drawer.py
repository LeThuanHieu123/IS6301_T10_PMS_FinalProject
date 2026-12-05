"""CR-026 E2E, the drawer of a KPI, the tables and the notice bar (decision 0028 B1 - B7): the frames KRA (closed) and KPI (open)
that keep their state between Trước / Sau, "Xem thêm" only when the text is cut, the table without a column Tiến độ, the
description of the KRA, the bar of the deadlines that closes and comes back, "L1 chưa đánh giá" for the employee (BR-36.7),
the file of a KPI downloaded, and the measures at 1280 and 1440 px (width of the drawers, no sideways scroll, contrast of the
notice bar). Only what is seen on the page."""
import re
from pathlib import Path

import pytest
from conftest import token
from playwright.sync_api import Page, expect
from test_inc6_midyear import call, draft, drawer, open_kpi, scenario

from app.data.db import SessionLocal
from app.data.library_tables import Kpi, Kra

PDF = {'name': 'phieu_danh_gia.pdf', 'mimeType': 'application/pdf', 'buffer': b'%PDF-1.4 phieu danh gia'}


LONG = ' '.join(['Đo mức độ hoàn thành các hoạt động giảng dạy trong nửa đầu năm học, gồm giáo án, dự giờ và phản hồi.'] * 4)   # ~420 letters


def DAY(iso: str) -> str:
    """2026-07-15 → 15/07/2026"""
    return f'{iso[8:10]}/{iso[5:7]}/{iso[:4]}'


def frames(d):
    """The two buttons that open and close the frames: [KRA, KPI]."""
    return d.locator('h3 > button[aria-expanded]')


@pytest.mark.ts('TS-36.1')
def test_frames_kra_closed_kpi_open_and_kept_between_sau_and_truoc(page: Page, login):
    scenario('S-MY2026')
    login('EMP-022', '/my-review')
    d = open_kpi(page, 'ACA-01')
    kra, kpi = frames(d).nth(0), frames(d).nth(1)
    expect(kra).to_have_attribute('aria-expanded', 'false')                                # KRA closed at first, its name in grey beside it
    expect(kpi).to_have_attribute('aria-expanded', 'true')
    expect(d).not_to_contain_text('Số KPI:')
    kra.click()
    expect(kra).to_have_attribute('aria-expanded', 'true')
    for line in ('Trọng số KRA', 'Số KPI:'):
        expect(d).to_contain_text(line)
    expect(d).to_contain_text('Trọng số trong KRA')                                         # the KPI line has its labels
    expect(d).to_contain_text('Trọng số hiệu lực')
    kpi.click()                                                                             # KPI closed, KRA open: both stay for the next KPI
    d.get_by_role('button', name='Sau').click()
    expect(d).to_contain_text('KPI 2 / 11')
    expect(frames(d).nth(0)).to_have_attribute('aria-expanded', 'true')
    expect(frames(d).nth(1)).to_have_attribute('aria-expanded', 'false')
    d.get_by_role('button', name='Hủy').click()                                             # a drawer opened again starts as at first
    d = open_kpi(page, 'ACA-01')
    expect(frames(d).nth(0)).to_have_attribute('aria-expanded', 'false')
    expect(frames(d).nth(1)).to_have_attribute('aria-expanded', 'true')


@pytest.mark.ts('TS-36.1')
def test_kra_frame_shows_the_library_description_cut_after_three_lines(page: Page, login):
    """Decision 0028 C4 + CR-026 mục F.2: the description of the KRA sits in the open frame, under the code and weight."""
    scenario('S-MY2026')
    with SessionLocal() as db:
        db.get(Kra, 'KRA-01').description = LONG
        db.commit()
    login('EMP-022', '/my-review')
    d = open_kpi(page, 'ACA-01')
    expect(d).not_to_contain_text(LONG[:30])                                                # KRA closed: only its name
    frames(d).nth(0).click()
    expect(d.get_by_text(LONG[:30])).to_have_count(1)
    expect(d.get_by_role('button', name='Xem thêm')).to_have_count(1)                       # the KPI description is short: this one is the KRA's
    d.get_by_role('button', name='Xem thêm').click()
    expect(d.get_by_role('button', name='Thu gọn')).to_have_attribute('aria-expanded', 'true')


@pytest.mark.ts('TS-36.1')
def test_xem_them_shows_only_when_the_description_is_cut(page: Page, login):
    scenario('S-MY2026')
    with SessionLocal() as db:                                                              # the seed descriptions are short: give ACA-01 a long one
        db.get(Kpi, 'ACA-01').description = LONG
        db.commit()
    login('EMP-022', '/my-review')
    d = open_kpi(page, 'ACA-01')
    cut = "el => { const t = el.querySelector('.line-clamp-3'); return !!t && t.scrollHeight > t.clientHeight + 1 }"
    box = d.get_by_text(LONG[:30]).first.locator('..')                                      # the box that holds the description
    assert d.evaluate(cut)
    expect(d.get_by_role('button', name='Xem thêm')).to_have_count(1)                       # cut after 3 lines: the button is there
    short = box.evaluate('el => el.clientHeight')
    d.get_by_role('button', name='Xem thêm').click()
    expect(d.get_by_role('button', name='Thu gọn')).to_have_attribute('aria-expanded', 'true')
    assert box.evaluate('el => el.clientHeight') > short                                    # the whole text shows
    d.get_by_role('button', name='Thu gọn').click()
    expect(d.get_by_role('button', name='Xem thêm')).to_have_count(1)
    d.get_by_role('button', name='Sau').click()                                             # the next KPI has a short description: no button
    expect(d).to_contain_text('KPI 2 / 11')
    assert not d.evaluate(cut)
    expect(d.get_by_role('button', name='Xem thêm')).to_have_count(0)


@pytest.mark.ts('TS-36.1')
def test_kpi_table_has_no_progress_column_and_the_top_bar_stays(page: Page, login):
    scenario('S-MY2026')
    login('EMP-022', '/my-review')
    open_kpi(page, 'ACA-01').get_by_role('button', name='Hủy').click()
    table = page.get_by_role('table', name=re.compile('^KPI của KRA')).first
    expect(table.get_by_role('columnheader', name='Target')).to_have_count(1)
    expect(table.get_by_role('columnheader', name='Tiến độ')).to_have_count(0)
    expect(page.get_by_role('table').get_by_role('progressbar')).to_have_count(0)           # no bar in the KRA table or the KPI tables
    expect(page.get_by_role('region', name='Tiến độ đánh giá')).to_contain_text('KPI đã đánh giá')   # the count of KPI rated stays (CR-028 card)


@pytest.mark.ts('TS-36.1')
def test_deadline_bar_closes_and_xem_han_opens_it_again(page: Page, login):
    scenario('S-MY2026')
    due = call('GET', '/api/goal-sheets/GS-2026-022/mid-year', token('EMP-022'))['dates']
    login('EMP-022', '/my-review')
    bar = page.get_by_role('status').filter(has_text='Hạn đánh giá Mid-Year')
    expect(bar).to_contain_text(f'Tự đánh giá: trước {DAY(due["self_due"])} (hạn để nhắc)')
    expect(bar).to_contain_text(f'L1 đánh giá: trước {DAY(due["l1_due"])} (hạn để nhắc)')
    expect(bar).to_contain_text(f'Submit được tới hết {DAY(due["close"])}')
    bar.get_by_role('button', name='Đóng').click()
    expect(bar).to_have_count(0)
    page.reload()                                                                           # remembered in this browser, for this person
    expect(page.get_by_role('button', name='Xem hạn')).to_be_visible()
    expect(bar).to_have_count(0)
    page.get_by_role('button', name='Xem hạn').click()
    expect(bar).to_be_visible()
    expect(page.get_by_role('button', name='Xem hạn')).to_have_count(0)
    bar.get_by_role('button', name='Đóng').click()
    login('EMP-020', '/team-review/GS-2026-022')                                            # the L1 never closed it: it shows for them
    expect(bar).to_be_visible()


@pytest.mark.br('BR-36.7')
@pytest.mark.ts('TS-36.1')
def test_employee_reads_l1_chua_danh_gia_until_the_l1_submits(page: Page, login):
    scenario('S-MY2026')
    draft('GS-2026-022', 'EMP-022', 'Employee', submit=True)
    login('EMP-022', '/my-review')
    d = open_kpi(page, 'ACA-01')
    expect(d.get_by_role('region', name='L1 đánh giá')).to_contain_text('L1 chưa đánh giá')   # the block
    expect(d.get_by_text('L1 chưa đánh giá')).to_have_count(2)                                 # the block and the box Achievement (Manager)
    d.get_by_role('button', name='Đóng').first.click()
    expect(page.get_by_role('row').filter(has_text='ACA-01').last).to_contain_text('L1 chưa đánh giá')                    # the cell of the table
    expect(page.locator('main')).not_to_contain_text('Hiện sau khi công bố')
    draft('GS-2026-022', 'EMP-020', 'L1', submit=True)
    page.reload()
    d = open_kpi(page, 'ACA-01')
    expect(d).not_to_contain_text('L1 chưa đánh giá')
    expect(d.get_by_role('region', name='L1 đánh giá')).to_contain_text('Đã Submit')


@pytest.mark.ts('TS-36.1')
def test_file_of_a_kpi_is_uploaded_and_downloaded_in_the_drawer(page: Page, login):
    scenario('S-MY2026')
    login('EMP-022', '/my-review')
    d = open_kpi(page, 'ACA-01')
    d.get_by_label('Tải file lên ACA-01').set_input_files(PDF)
    expect(page.get_by_text('Đã tải phieu_danh_gia.pdf')).to_be_visible()
    with page.expect_download() as got:
        d.get_by_role('button', name='phieu_danh_gia.pdf', exact=True).click()
    assert got.value.suggested_filename == 'phieu_danh_gia.pdf'
    assert Path(got.value.path()).read_bytes() == PDF['buffer']


def contrast(el) -> list[float]:
    """Contrast of the text of a notice bar against its ground, and of its icon (WCAG 2.1): the colours are read as the page
    paints them (a canvas turns any CSS colour into sRGB), nothing is estimated from a name."""
    return el.evaluate("""box => {
        const rgba = (css) => {
          const c = document.createElement('canvas')
          c.width = c.height = 1
          const x = c.getContext('2d', { willReadFrequently: true })
          x.fillStyle = css; x.fillRect(0, 0, 1, 1); return [...x.getImageData(0, 0, 1, 1).data]
        }
        const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4 }
        const lum = ([r, g, b]) => 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
        const ratio = (a, b) => { const [hi, lo] = [lum(a), lum(b)].sort((p, q) => q - p); return (hi + 0.05) / (lo + 0.05) }
        const ground = rgba(getComputedStyle(box).backgroundColor)
        return [ratio(rgba(getComputedStyle(box).color), ground), ratio(rgba(getComputedStyle(box.querySelector('svg')).color), ground)]
    }""")


@pytest.mark.parametrize('width', [1280, 1440])
def test_widths_no_sideways_scroll_and_notice_contrast(page: Page, login, width: int):
    page.set_viewport_size({'width': width, 'height': 900})
    scenario('S-MY2026')
    login('EMP-022', '/my-review')
    assert page.evaluate('document.documentElement.scrollWidth <= document.documentElement.clientWidth')   # no sideways scroll
    d = open_kpi(page, 'ACA-01')
    assert round(d.bounding_box()['width']) == 896                                          # the drawer of a KPI: sm:max-w-4xl
    mine = d.get_by_role('region', name='Tự đánh giá')                                      # the block of the side being rated: ~30% | the rest
    assert 0.28 <= mine.evaluate('el => el.children[0].getBoundingClientRect().width / (el.clientWidth - 40)') <= 0.32
    for tab in ('Đánh giá', 'Comment'):                                                     # nothing wider than the drawer, on both tabs
        d.get_by_role('tab', name=re.compile(f'^{tab}')).click()
        assert d.get_by_role('tabpanel').evaluate('el => el.scrollWidth <= el.clientWidth + 1')
    d.get_by_role('button', name='Hủy').click()
    page.get_by_role('button', name=re.compile('^Comment')).click()
    expect(drawer(page)).to_have_count(1)
    assert round(drawer(page).bounding_box()['width']) == 768                               # the drawer of all comments: sm:max-w-3xl
    page.keyboard.press('Escape')
    login('EMP-004', '/demo/design-system')                                                 # the three tones of the notice bar
    for title, floor in (('Hạn đánh giá Mid-Year', 4.5), ('Chưa đủ mục tiêu', 4.5), ('Không Submit được', 4.5)):
        text, icon = contrast(page.locator('[role=status], [role=alert]').filter(has_text=title).first)
        assert text >= floor and icon >= 3, f'{title}: text {text:.1f} : 1, icon {icon:.1f} : 1'
