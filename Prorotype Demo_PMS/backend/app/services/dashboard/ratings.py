"""Scored goal sheets and KPI/KRA aggregates (D5, D6, D8, D9)."""
from collections import Counter, defaultdict

from app.core import visibility as vis
from app.services.dashboard.scope import l1_key
from app.services.dashboard.tables import PERSON, avg, percent, person, table
from app.services.goal import build
from app.services.midyear import notes
from app.services.normalization.final_view import final
from app.services.org.people import display_name
from app.services.rating import progress, score
from app.services.yearend import scoring


def scored(rows):
    return [r for r in rows if vis.can_see(r.role, vis.YE_SCORE, r.sheet) and r.sheet.pre_norm_score is not None]


def differences(db, rows):
    groups, kpis = defaultdict(list), defaultdict(list)
    people = []
    for row in scored(rows):
        gs = row.sheet
        self_level = score.level_of(gs.ye_self_score)
        l1_level = score.level_of(gs.ye_l1_score)
        gap = abs(score.POINTS[self_level] - score.POINTS[l1_level])
        if gap >= 2:
            people.append([*person(row), self_level, l1_level, gap])
        for label, code in (('Campus', row.cycle.org_code), ('Phòng ban', row.employee.dept_code), ('L1', l1_key(db, row, 'D5'))):
            groups[(label, code)].append(gap)
        for x in build.lines(db, gs):
            if x.ye_self_level and x.ye_l1_level:
                kpis[(x.kpi_code, x.kpi_name)].append(abs(score.POINTS[x.ye_self_level] - score.POINTS[x.ye_l1_level]))
    ranked = sorted(((code, name, avg(gaps)) for (code, name), gaps in kpis.items()), key=lambda r: (-r[2], r[0]))
    return [table('Chênh lệch trung bình theo nhóm', ('Nhóm', 'Mã', 'Số nhân viên', 'Số mức chênh trung bình'),
                  ([kind, code, len(gaps), avg(gaps)] for (kind, code), gaps in groups.items())),
            table('KPI chênh lệch nhiều nhất', ('Mã KPI', 'KPI', 'Số mức chênh trung bình'), ranked),
            table('Chênh từ 2 mức trở lên', (*PERSON, 'Tự đánh giá', 'L1 đánh giá', 'Số mức chênh'), people)]


def suggested(line):
    value = progress.evaluate(line, 'YE', line.ye_l1_achievement)['suggested']
    return (value != line.ye_l1_level) if value and line.ye_l1_level else None


def trends(db, rows, baseline):
    campuses = defaultdict(list)
    groups = defaultdict(list)
    for row in scored(baseline):
        campuses[row.cycle.org_code].append(row.sheet.ye_l1_score)
    for row in scored(rows):
        groups[(row.cycle.org_code, l1_key(db, row, 'D6'))].append(row)
    trends = []
    for (org, l1), group in groups.items():
        points = [r.sheet.ye_l1_score for r in group]
        rating = Counter(map(score.level_of, points))
        overrides = [changed for r in group for x in build.lines(db, r.sheet)
                     if (changed := suggested(x)) is not None]
        trends.append([org, l1, display_name(db, l1) if l1 else None, len(group), avg(points), avg(campuses[org]),
                       percent(sum(overrides), len(overrides)), *[rating[level] for level in score.POINTS]])
    return [table('Xu hướng theo L1 và campus', ('Campus', 'Mã L1', 'L1', 'Số nhân viên', 'Điểm TB L1', 'Điểm TB campus',
                                                'Đổi mức gợi ý (%)', *score.POINTS), trends)]


def analysis(db, rows):
    kpis, kras = defaultdict(list), defaultdict(list)
    for row in scored(rows):
        gs, org = row.sheet, row.cycle.org_code
        lines = build.lines(db, gs)
        for x in lines:
            if x.ye_kpi_score is not None:
                kpis[(org, x.kpi_code, x.kpi_name)].append((x.ye_kpi_score, suggested(x)))
        names = {x.kra_code: x.kra_name for x in lines}
        for k in scoring.result(db, gs)['kras']:
            kras[(org, k['kra_code'], names[k['kra_code']])].append(k['score'])
    kpi_rows = []
    for key, vals in sorted(kpis.items()):
        levels = Counter(score.level_of(p) for p, _ in vals)
        overrides = [c for _, c in vals if c is not None]
        kpi_rows.append([*key, avg([p for p, _ in vals]), percent(levels['1A'], len(vals)),
                         percent(levels['5B'], len(vals)), percent(sum(overrides), len(overrides))])
    return [table('Điểm KPI theo campus', ('Campus', 'Mã KPI', 'KPI', 'Điểm TB', '1A (%)', '5B (%)',
                                          'Đổi mức gợi ý (%)'), kpi_rows),
            table('Điểm KRA theo campus', ('Campus', 'Mã KRA', 'KRA', 'Điểm TB'),
                  ([*key, avg(v)] for key, v in sorted(kras.items())))]


def history(db, rows, staff=False):
    show_norm = any(r.role != 'EMP' for r in rows) if rows else staff
    results, ratings, kras, comments = [], [], [], []
    for row in rows:
        g, role = row.sheet, row.role
        display = final(db, role, g)
        pre = vis.can_see(role, vis.YE_SCORE, g) and g.pre_norm_score is not None
        recorded_l1 = display_name(db, g.l1_emp_code) if g.l1_emp_code else None
        scores = (
            [g.ye_self_score if pre or display else None, g.pre_norm_score if pre else None,
             g.norm_pct * 100 if g.status == 'Published' and role != 'EMP' and g.norm_pct is not None else None,
             g.ye_l1_score if pre or display else None, display['score'] if display else None]
            if show_norm else
            [g.ye_self_score if pre or display else None, g.ye_l1_score if pre or display else None]
        )
        results.append([*person(row), row.cycle.appraisal_year, row.cycle.status, display['level'] if display else None,
                        *scores, recorded_l1, display['note'] or display['message'] if display else None])
        if pre:
            kras.extend([*person(row), k['kra_code'], k['kra_name'], k['score']] for k in scoring.view(db, g)['kras'])
        my_self = vis.can_see(role, vis.MY_SELF, g)
        my_l1 = g.my_l1_submitted_at is not None and vis.can_see(role, vis.MY_L1, g)
        ye_self = vis.can_see(role, vis.YE_SELF, g) or vis.can_see(role, vis.YE_SELF_5B, g)
        ye_l1 = g.status in vis.YE_AFTER_L1 and vis.can_see(role, vis.YE_L1, g)
        if ye_l1 and g.status == 'Published':
            comments.extend([*person(row), key, note.content] for key, note in notes.of_sheet(db, g, 'L1', 'YE').items())
        for x in build.lines(db, g):
            if any((my_self, my_l1, ye_self, ye_l1)):
                ratings.append([*person(row), x.kra_code, x.kpi_code, x.kpi_name, x.my_self_level if my_self else None,
                                x.my_l1_level if my_l1 else None, x.ye_self_level if ye_self else None,
                                x.ye_l1_level if ye_l1 else None])
    columns = ((*PERSON, 'Năm', 'Giai đoạn', 'Final rating', 'Điểm Self', 'Điểm trước chuẩn hóa',
                'Mức chuẩn hóa (%)', 'Điểm L1', 'Điểm sau chuẩn hóa', 'L1 đã lưu', 'Ghi chú') if show_norm else
               (*PERSON, 'Năm', 'Giai đoạn', 'Final rating', 'Điểm Self', 'Điểm L1', 'L1 đã lưu', 'Ghi chú'))
    return [table('Kết quả theo chu kỳ', columns, results),
            table('So sánh Mid-Year và Year-End', (*PERSON, 'KRA', 'Mã KPI', 'KPI', 'Mid-Year Self', 'Mid-Year L1',
                                                    'Year-End Self', 'Year-End L1'), ratings),
            table('Điểm KRA', (*PERSON, 'Mã KRA', 'KRA', 'Điểm Year-End'), kras),
            table('Nhận xét của L1 sau công bố', (*PERSON, 'Mã KPI', 'Nhận xét'), comments)]
