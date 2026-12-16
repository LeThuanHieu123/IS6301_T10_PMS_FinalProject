"""INC-9 Dashboard UX rework: every chart prints the numbers of the report API, nothing else (BR-36.6, BR-27.2, DR-14).
Each test reads the same endpoint the page reads, with the same token, and checks the chart against it, plus a few
figures of the scenario itself so a wrong API would not pass silently either."""
import re
from decimal import ROUND_HALF_UP, Decimal

import pytest
from conftest import WEB, api
from playwright.sync_api import expect
from test_inc6_midyear import scenario


def vn(value, unit=''):
    """The page's number: at most 2 decimals, half-up, Vietnamese comma, no thousands dot ("89,47%", "2026")."""
    d = Decimal(str(value)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP).normalize()
    text = format(d, 'f').replace('.', ',')
    return f'{text}{unit}'


def score4(value):
    return format(Decimal(str(value)).quantize(Decimal('0.0001'), rounding=ROUND_HALF_UP), 'f')


def table(report, title):
    t = next(t for t in report['tables'] if t['title'] == title)
    return [dict(zip(t['columns'], row, strict=True)) for row in t['rows']]


@pytest.mark.ts('TS-20.1')
@pytest.mark.br('BR-36.6', 'BR-27.2')
@pytest.mark.req('OV-CHR', 'D7')
def test_overview_charts_print_the_api_numbers(page, login):
    scenario('S-YELATE2026')
    tok = login('EMP-004', '/dashboard')
    data = api('/api/dashboard/overview?year=2026', token=tok)
    tab = data['tabs'][0]
    steps = page.get_by_role('list', name='Tiến độ chu kỳ')
    for m in tab['metrics']:
        if m['report'] == 'D1' and (m['note'] or '').endswith('nhân viên') and '/' in m['note']:
            row = steps.get_by_role('listitem').filter(has_text=m['label'])
            expect(row).to_contain_text(vn(m['value'].rstrip('%'), '%'))
            expect(row).to_contain_text(m['note'])
    # scenario figures (43 people of 2026): 40 of 43 self-rated Mid-Year
    expect(steps.get_by_role('listitem').filter(has_text='Tự đánh giá Mid-Year')).to_contain_text('93,02%')
    expect(steps.get_by_role('listitem').filter(has_text='Tự đánh giá Mid-Year')).to_contain_text('40/43 nhân viên')
    # heatmap of the campuses = "Tiến độ theo nhóm (%)" rows of the group Campus
    heat = page.get_by_role('table', name='Tiến độ theo nhóm (%) · Campus')
    groups = [r for r in next(t for t in tab['tables'] if t['title'] == 'Tiến độ theo nhóm (%)')['rows'] if r[0] == 'Campus']
    for r in groups:
        cells = heat.get_by_role('row').filter(has=page.get_by_role('rowheader', name=r[1]))
        expect(cells.get_by_role('cell')).to_have_text([vn(v, '%') for v in r[3:]])
    expect(heat.get_by_role('row').filter(has_text='C01').get_by_role('cell').nth(2)).to_have_text('89,47%')
    # bell curve: Final is not drawn before publish; the warning lists every level over the tolerance (BR-27.2)
    legend = page.get_by_role('list', name='Chú thích · Phân bố 2026')
    expect(legend).to_contain_text('Ideal (Standard)')
    expect(legend).to_contain_text('Actual (Pre Norm)')
    expect(legend).not_to_contain_text('Final (Post Norm)')
    warn = next(t for t in tab['tables'] if t['title'].startswith('Cảnh báo lệch'))
    bar = page.locator('main').get_by_role('status').filter(has_text='mức lệch guideline')
    expect(bar).to_contain_text(f"{len(warn['rows'])} mức lệch guideline")
    expect(bar).to_contain_text('Ngoài mức lệch cho phép của từng mức.')
    expect(bar).to_contain_text('Actual (Pre Norm)')
    expect(bar).to_contain_text('2B: Ideal 5 nhân viên (12%) · Actual 13 nhân viên (30,95%) · lệch +18,95 điểm phần trăm')
    expect(bar).to_contain_text('lệch −')
    bar_text = bar.inner_text()
    assert not re.search(r'\d+,\d+ nhân viên', bar_text), bar_text
    assert not re.search(r'dung sai', page.locator('main').inner_text(), re.I)
    people_tbl = page.get_by_role('table', name='Tiến độ từng nhân viên')
    emp22_row = people_tbl.get_by_role('row').filter(has_text='EMP-022')
    expect(emp22_row).to_contain_text('Lâm Thị Thu')
    expect(emp22_row).not_to_contain_text('EMP-020')


@pytest.mark.ts('TS-20.1')
@pytest.mark.br('BR-36.6')
@pytest.mark.req('D1', 'D6', 'D10')
def test_report_charts_d1_d6_d10_match_the_api(page, login):
    scenario('S-PUB2026')
    tok = login('EMP-004', '/dashboard/reports/D1?year=2026')
    d1 = api('/api/dashboard/reports/D1?year=2026', token=tok)
    funnel = page.get_by_role('list', name='Phễu tiến độ')
    for row in table(d1, 'Phễu tiến độ'):
        item = funnel.get_by_role('listitem').filter(has_text=row['Giai đoạn'])
        expect(item).to_contain_text(vn(row['Tỷ lệ (%)'], '%'))
        expect(item).to_contain_text(f"{row['Hoàn thành']}/{row['Tổng']} nhân viên")
    expect(funnel.get_by_role('listitem').filter(has_text='Công bố')).to_contain_text('97,67%42/43 nhân viên')   # S-PUB2026: 42 of 43 published

    page.goto(WEB + '/dashboard/reports/D6?year=2026')
    d6 = api('/api/dashboard/reports/D6?year=2026', token=tok)
    dots = page.get_by_role('list', name='Xu hướng theo L1 và campus · điểm trung bình')
    rows = table(d6, 'Xu hướng theo L1 và campus')
    expect(dots.get_by_role('listitem')).to_have_count(len(rows))
    for row in rows:
        item = dots.get_by_role('listitem').filter(has_text=row['L1'] or 'Chưa có người đánh giá')
        expect(item).to_contain_text(score4(row['Điểm TB L1']))
        expect(item).to_contain_text(f"campus {score4(row['Điểm TB campus'])}")

    page.goto(WEB + '/dashboard/reports/D10?year=2026')
    d10 = api('/api/dashboard/reports/D10?year=2026', token=tok)
    impact = table(d10, 'Mức áp dụng và tác động')
    up, down = sum(r['Lên mức'] for r in impact), sum(r['Xuống mức'] for r in impact)
    tiles = page.get_by_role('list', name='Mức áp dụng và tác động')
    expect(tiles.get_by_role('listitem').filter(has_text='Nhân viên lên mức')).to_contain_text(str(up))
    expect(tiles.get_by_role('listitem').filter(has_text='Nhân viên xuống mức')).to_contain_text(str(down))
    bars = page.get_by_role('list', name='Mức áp dụng và tác động · số nhân viên đổi mức').get_by_role('listitem')
    expect(bars).to_have_count(len(impact))
    for i, r in enumerate(impact):
        expect(bars.nth(i)).to_have_attribute('aria-label', f"{r['Campus / nhân viên']}: Xuống mức {r['Xuống mức']}, Lên mức {r['Lên mức']}")
    assert up + down > 0, 'S-PUB2026 moves people between levels'
    impact_tbl = page.get_by_role('table', name='Mức áp dụng và tác động')
    expect(impact_tbl).to_contain_text('Campus Hà Nội')
    expect(impact_tbl).to_contain_text('NL-M15 (−15%)')
    expect(impact_tbl).to_contain_text('Theo mức gợi ý của campus')
    expect(bars.first).to_contain_text('NL-M15 (−15%)')
    hist_tbl = page.get_by_role('table', name='Lịch sử áp mức')
    expect(hist_tbl).to_contain_text('NL-M15 (−15%)')
    time_cells = hist_tbl.locator('tbody tr').first.get_by_role('cell').last.inner_text()
    assert re.fullmatch(r'\d{2}/\d{2}/\d{4} \d{2}:\d{2}', time_cells), time_cells
    d10_text = page.locator('main').inner_text()
    assert not re.search(r'\bpool\b', d10_text, re.I)
    assert not re.search(r'dung sai', d10_text, re.I)


@pytest.mark.ts('TS-20.1')
@pytest.mark.req('DR-14', 'D7', 'OV-EMP')
def test_campus_hr_sees_final_line_after_publish_and_employee_tab(page, login):
    scenario('S-PUB2026')
    tok = login('EMP-041', '/dashboard/reports/D7?year=2026')
    d7 = api('/api/dashboard/reports/D7?year=2026', token=tok)
    dist = table(d7, 'Phân bố 2026')
    legend = page.get_by_role('list', name='Chú thích · Phân bố 2026')
    expect(legend).to_contain_text('Final (Post Norm)')                   # DR-14: after publish both, with their names
    grid = page.get_by_role('table', name='Phân bố 2026')
    for r in dist:
        row = grid.get_by_role('row').filter(has=page.get_by_role('cell', name=r['Mức'], exact=True))
        expect(row).to_contain_text(vn(r['Actual (Pre Norm) %']))
        if r['Final (Post Norm) %'] is not None:
            expect(row).to_contain_text(vn(r['Final (Post Norm) %']))
    warn_bar = page.locator('main').get_by_role('status').filter(has_text='mức lệch guideline')
    warn_text = warn_bar.inner_text()
    assert warn_text.index('Final (Post Norm)') < warn_text.index('Actual (Pre Norm)')
    assert not re.search(r'\d+,\d+ nhân viên', warn_text), warn_text
    assert not re.search(r'dung sai', page.locator('main').inner_text(), re.I)
    warn_tbl = page.get_by_role('table', name='Cảnh báo lệch guideline trong phạm vi được xem')
    expect(warn_tbl.get_by_role('columnheader', name='Đường', exact=True)).to_be_visible()
    expect(warn_tbl.get_by_role('columnheader', name='Lệch (điểm phần trăm)', exact=True)).to_be_visible()

    tok = login('EMP-022', '/dashboard')
    mine = next(t for t in api('/api/dashboard/overview?year=2026', token=tok)['tabs'] if t['role'] == 'EMP')
    weights = page.get_by_role('list', name='KRA và trọng số của tôi')
    for _code, name, weight in next(t for t in mine['tables'] if t['title'] == 'KRA của tôi')['rows']:
        expect(weights.get_by_role('listitem').filter(has_text=name)).to_contain_text(f'{vn(weight)}%')
    expect(weights.get_by_role('listitem').filter(has_text='Teaching Quality')).to_contain_text('30%')
    result = page.get_by_role('list', name='Kết quả theo chu kỳ')
    expect(result.get_by_role('listitem').filter(has_text='Final rating')).to_contain_text('2B')
    expect(result.get_by_role('listitem').filter(has_text='Điểm Self')).to_contain_text('8.0800')
    expect(result.get_by_role('listitem').filter(has_text='Điểm sau chuẩn hóa')).to_have_count(0)
    expect(result).to_contain_text('Chu kỳ 2026')                         # a year, never "2.026"
    expect(page.get_by_role('columnheader', name='Mã nhân viên')).to_have_count(0)
    expect(page.get_by_role('columnheader', name='Điểm trước chuẩn hóa', exact=True)).to_have_count(0)
    expect(page.get_by_role('columnheader', name='Giai đoạn', exact=True)).to_be_visible()
    expect(page.get_by_role('columnheader', name='Chu kỳ', exact=True)).to_have_count(0)
