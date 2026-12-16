"""Dashboard uses demo scopes and the closed cycle through the HTTP entry points."""
import pytest
from inc8_helpers import CHR_004, EMP_022, L1_020, login, ok, user


@pytest.mark.req('PM-37', 'OV-EMP', 'D9', 'DR-34')
@pytest.mark.ts('TS-20.1')
def test_employee_dashboard_and_closed_cycle(db, client):
    from io import BytesIO
    from zipfile import ZipFile

    masked = ('Điểm trước chuẩn hóa', 'Mức chuẩn hóa (%)', 'Điểm sau chuẩn hóa')
    headers = login(client, EMP_022)
    overview = ok(client.get('/api/dashboard/overview?year=2025', headers=headers))
    assert [tab['role'] for tab in overview['tabs']] == ['EMP']
    assert [r['id'] for r in overview['reports']] == ['D9']
    ov_result = next(t for t in overview['tabs'][0]['tables'] if t['title'] == 'Kết quả theo chu kỳ')
    assert all(col not in ov_result['columns'] for col in masked)
    for suffix in ('D5', 'D5/export'):
        assert client.get(f'/api/dashboard/reports/{suffix}', headers=headers).status_code == 403

    report = ok(client.get('/api/dashboard/reports/D9?year=2025', headers=headers))
    cols = report['tables'][0]['columns']
    assert 'Giai đoạn' in cols and 'Chu kỳ' not in cols
    assert all(col not in cols for col in masked)
    rows = report['tables'][0]['rows']
    assert [row[0] for row in rows] == ['EMP-022']
    assert rows[0][5] in {'1A', '1B', '2A', '2B', '3A', '3B', '4A', '4B', '5A', '5B'}
    assert rows[0][6] is not None and rows[0][7] is not None
    file = client.get('/api/dashboard/reports/D9/export?year=2025', headers=headers)
    assert file.status_code == 200 and file.content.startswith(b'PK')
    with ZipFile(BytesIO(file.content)) as z:
        sheet_xml = z.read('xl/worksheets/sheet1.xml').decode()
        assert all(col not in sheet_xml for col in masked)

    corp_d9 = ok(client.get('/api/dashboard/reports/D9?year=2025&employee=EMP-022', headers=login(client, CHR_004)))['tables'][0]
    assert all(col in corp_d9['columns'] for col in masked)
    assert all(corp_d9['rows'][0][i] is not None for i in (7, 8, 10))


@pytest.mark.br('BR-36.9@INC-9')
@pytest.mark.req('DR-36@INC-9', 'OV-CAHR', 'OV-L1', 'OV-CHR', 'D1')
def test_overview_scope_and_tabs(db, client):
    campus = login(client, user(db, 'EMP-027'))
    l1 = login(client, L1_020)
    corp = login(client, CHR_004)
    for headers, role in ((campus, 'CAHR'), (l1, 'L1')):
        overview = ok(client.get('/api/dashboard/overview', headers=headers))
        assert [tab['role'] for tab in overview['tabs']] == [role, 'EMP']
    report = ok(client.get('/api/dashboard/reports/D1?year=2025', headers=campus))
    people = report['tables'][-1]['rows']
    assert {r[2] for r in people} == {'C01'}
    assert 'EMP-027' not in {r[0] for r in people}
    assert ok(client.get('/api/dashboard/overview', headers=corp))['tabs'][0]['role'] == 'CHR'


@pytest.mark.br('BR-36.6')
@pytest.mark.req('DR-14', 'PM-35@INC-9', 'D7', 'D10')
@pytest.mark.ts('TS-20.1', 'TS-37.3')
def test_role_and_stage_visibility(db, client):
    from decimal import Decimal

    from inc8_helpers import apply_pool, late, publish

    late(db)
    hr = login(client, user(db, 'EMP-027'))
    manager = login(client, L1_020)
    employee = login(client, EMP_022)
    corp = login(client, CHR_004)

    def report(report_id, h, **filters):
        return ok(client.get(f'/api/dashboard/reports/{report_id}', params={'year': 2026, **filters}, headers=h))

    def overview(h):
        return ok(client.get('/api/dashboard/overview', headers=h, params={'year': 2026}))['tabs'][0]

    hr_card = next(m for m in overview(hr)['metrics'] if m['label'] == 'Tự đánh giá Year-End')
    c01 = report('D1', corp, org='C01')['tables'][0]['rows']
    assert hr_card['note'].endswith('/16 nhân viên')
    assert c01[4][2] == 19
    assert 'D10' not in {r['id'] for r in overview(hr)['reports']}

    ok(apply_pool(client, corp, 'C01', 'NL-M15'))
    for staff in (hr, manager):
        rows = report('D7', staff, compare_year=2025)['tables']
        assert all(row[5] is None for row in rows[0]['rows'])
        assert any(row[5] is not None for row in rows[1]['rows'])
        total = sum(row[2] for row in rows[0]['rows'])
        if staff is hr:
            assert total == 16
        expected = {code: round(Decimal(count) * 100 / total - Decimal(ideal), 2)
                    for code, ideal, count, *_ in rows[0]['rows'] if abs(Decimal(count) * 100 / total - Decimal(ideal)) > 5}
        assert rows[-1]['columns'] == ['Năm', 'Đường', 'Mức', 'Ideal (nhân viên)', 'Ideal (%)',
                                       'Thực tế (nhân viên)', 'Thực tế (%)', 'Lệch (điểm phần trăm)']
        scoped_alerts = {r[2]: round(Decimal(r[7]), 2) for r in rows[-1]['rows'] if r[0] == 2026}
        assert scoped_alerts == expected
        assert all(isinstance(r[3], int) and isinstance(r[5], int) for r in rows[-1]['rows'])
        assert rows[-1]['title'] == 'Cảnh báo lệch guideline trong phạm vi được xem'
        own_tab_alerts = next(t for t in overview(staff)['tables'] if t['title'] == rows[-1]['title'])
        assert own_tab_alerts['rows'] == [r for r in rows[-1]['rows'] if r[0] == 2026]
        d9 = report('D9', staff, employee='EMP-022')['tables'][0]['rows'][0]
        assert Decimal(d9[7]) == Decimal('7.758')
        assert d9[5] is None and d9[8] is None and d9[10] is None

    masked = ('Điểm trước chuẩn hóa', 'Mức chuẩn hóa (%)', 'Điểm sau chuẩn hóa')
    emp_d9 = report('D9', employee)['tables'][0]
    assert all(col not in emp_d9['columns'] for col in masked)
    employee_row = emp_d9['rows'][0]
    assert employee_row[5] is None and employee_row[7] is None
    assert client.get('/api/dashboard/reports/D10?year=2026', headers=hr).status_code == 403

    ok(publish(client, corp, 'C01'))
    for staff in (hr, manager, corp):
        d9_tbl = report('D9', staff, employee='EMP-022')['tables'][0]
        assert all(col in d9_tbl['columns'] for col in masked)
        d9 = d9_tbl['rows'][0]
        assert d9[5] == '2B' and Decimal(d9[10]) == Decimal('6.5943')
        if staff is not corp:
            assert any(row[5] is not None for row in report('D7', staff)['tables'][0]['rows'])
    emp_d9 = report('D9', employee)['tables'][0]
    assert all(col not in emp_d9['columns'] for col in masked)
    employee_row = emp_d9['rows'][0]
    assert employee_row[5] == '2B' and employee_row[7] is not None
    assert employee_row[9] == 'Đã điều chỉnh khi chuẩn hóa'
    d10_hr = report('D10', hr)['tables'][0]['rows']
    assert {r[0] for r in d10_hr} == {'C01'}
    assert {r[1] for r in d10_hr} == {'Campus Hà Nội'}
    d10_2025 = ok(client.get('/api/dashboard/reports/D10?year=2025&org=C01', headers=corp))['tables']
    assert d10_2025[0]['rows'][0][1] == 'Campus Hà Nội'
    assert d10_2025[0]['rows'][0][5] == 'Theo mức gợi ý của campus'


@pytest.mark.br('BR-45.5')
@pytest.mark.ts('TS-33.4')
def test_progress_uses_live_rater_and_backup(db, client):
    import datetime as dt

    from inc5_helpers import CHR_007
    from inc7b_helpers import hrms, year_end_2026

    year_end_2026(db, dt.date(2026, 11, 3))
    headers = login(client, CHR_007)
    hrms(client, headers, 'emp002-leaves')
    ok(client.post('/api/demo/hrms/employee-change', json={'emp_code': 'EMP-036', 'status': 'Inactive'}, headers=headers))
    people = ok(client.get('/api/dashboard/reports/D1?year=2026&org=C02', headers=headers))['tables'][-1]['rows']
    assert {r[0] for r in people if r[4] == 'Chưa có người đánh giá'} >= {'EMP-037', 'EMP-041', 'EMP-076'}
    named_raters = [r[4] for r in people if r[4] != 'Chưa có người đánh giá']
    assert named_raters and all(not r.startswith('EMP-') for r in named_raters)


@pytest.mark.req('DR-31@INC-9')
def test_current_manager_can_see_published_history(db, client):
    from app.data.org_tables import Employee

    path = '/api/dashboard/reports/D9?year=2025&employee=EMP-022'
    original_manager = login(client, L1_020)
    before = ok(client.get(path, headers=original_manager))['tables'][0]['rows'][0]
    db.get(Employee, 'EMP-022').reports_to = 'EMP-036'
    db.flush()
    new_manager = login(client, user(db, 'EMP-036'))
    after = ok(client.get(path, headers=new_manager))['tables'][0]['rows'][0]
    assert after == before
    assert ok(client.get(path, headers=original_manager))['tables'][0]['rows'] == []


@pytest.mark.br('BR-27.2')
@pytest.mark.ts('TS-13.2')
def test_full_cycle_warning_ignores_the_report_filter(db, client):
    from decimal import Decimal

    from inc5_helpers import sheet
    from test_inc8_norm_oracle import PEOPLE_ROWS, POOL

    actor = login(client, CHR_004)
    for i in PEOPLE_ROWS:
        sample = POOL[i]
        g = sheet(db, sample[0], 2025)
        g.status, g.pre_norm_level, g.final_level = 'Pre-Normalized', sample[7], None
    db.flush()

    def warnings():
        result = ok(client.get('/api/dashboard/reports/D7?year=2025&org=C02', headers=actor))
        overview = ok(client.get('/api/dashboard/overview?year=2025', headers=actor))
        both = result['tables'][-1]['rows']
        assert both == next(t['rows'] for t in overview['tabs'][0]['tables'] if t['title'].startswith('Cảnh báo lệch'))
        return both

    before = warnings()
    assert {r[2]: round(Decimal(r[7]), 2) for r in before} == {
        '2B': Decimal('18.23'), '3A': Decimal('-11.37'), '4A': Decimal('-5.02'),
    }
    assert all(isinstance(r[3], int) and isinstance(r[5], int) for r in before)
    for i in PEOPLE_ROWS:
        sample = POOL[i]
        g = sheet(db, sample[0], 2025)
        g.status, g.final_level = 'Normalized', sample[11]
    db.flush()
    assert warnings() == before
    d7_xlsx = client.get('/api/dashboard/reports/D7/export?year=2025', headers=actor)
    assert d7_xlsx.status_code == 200
    from io import BytesIO
    from zipfile import ZipFile

    with ZipFile(BytesIO(d7_xlsx.content)) as z:
        warn_xml = z.read('xl/worksheets/sheet2.xml').decode()
        assert 'Đường' in warn_xml and 'Ideal (nhân viên)' in warn_xml and 'Lệch (điểm phần trăm)' in warn_xml
        assert 'Số nhân viên lệch so với chuẩn' not in warn_xml and 'dung sai' not in warn_xml.lower()


@pytest.mark.req('D2', 'D3', 'D4', 'D5', 'D6', 'D8')
def test_report_content_and_excel_filter(db, client):
    from io import BytesIO
    from zipfile import ZipFile

    from inc8_helpers import late

    late(db)
    hr = login(client, CHR_004)

    def tables(code, **params):
        return ok(client.get(f'/api/dashboard/reports/{code}', headers=hr, params={'year': 2026, **params}))['tables']

    assert sum(r[1] for r in tables('D2', org='C01')[0]['rows']) == 19
    assert tables('D3', org='C01')[0]['rows']
    assert tables('D4', employee='EMP-027')[0]['rows'][0][-1] is True
    assert tables('D5', org='C01')[1]['rows']
    assert all(r[0] == 'C01' for r in tables('D6', org='C01')[0]['rows'])
    assert all(r[0] == 'C01' for r in tables('D8', org='C01')[0]['rows'])

    report = client.get('/api/dashboard/reports/D4/export?year=2026&employee=EMP-027', headers=hr)
    assert report.status_code == 200
    with ZipFile(BytesIO(report.content)) as z:
        xlsx = z.read('xl/worksheets/sheet1.xml').decode()
        assert 'EMP-027' in xlsx and 'EMP-022' not in xlsx


@pytest.mark.br('BR-27.2')
@pytest.mark.req('D7')
def test_d7_reads_the_guideline_kept_at_publish(db, client):
    """BR-27.3 on D7 (merge PR #4): C01 2026 is published (kept 3A 23%), then 1% moves from 3A to 3B in the settings in
    force. 2025 (5 campuses published, kept 3A 23%) still reads 23%; 2026 weighs C01 23% and the campuses not published
    22% by their rated people, so 3A lies strictly between 22% and 23%."""
    from decimal import Decimal

    from inc8_helpers import apply_pool, cid, late, publish
    from test_inc8_cr034_settings import _moved, _settings

    late(db)
    h = login(client, CHR_004)
    ok(apply_pool(client, h, 'C01', 'NL-M15'))
    ok(publish(client, h, 'C01'))
    c02 = cid(client, h, 'C02')
    ok(client.put('/api/normalization/settings', json={'guideline': _moved(_settings(client, h, c02)), 'min_pool_size': 5,
                                                       'cycle_id': c02}, headers=h))

    def ideal_3a(year):
        table = ok(client.get(f'/api/dashboard/reports/D7?year={year}', headers=h))['tables'][0]
        assert table['columns'][:2] == ['Mức', 'Ideal (Standard) %']
        return Decimal(str(next(r[1] for r in table['rows'] if r[0] == '3A')))

    assert ideal_3a(2025) == Decimal('23')
    assert Decimal('22') < ideal_3a(2026) < Decimal('23')
