"""Distributions (D7, BR-27.2) and scoped normalization history (D10)."""
from collections import defaultdict

from app.data.org_tables import OrgUnit
from app.services.dashboard.scope import Scope, matches
from app.services.dashboard.tables import table
from app.services.normalization import calc, history, pool, snapshot
from app.services.org.people import display_name


def _rated(row):
    g = row.sheet
    return g.pre_norm_level is not None and (g.status == 'Published' or (
        g.status in pool.IN_POOL and row.employee.status == 'Active'))


def guideline_of(db, rows) -> list[dict]:
    """The guideline the rows of one year are read against (BR-27.3, CR-034): each campus cycle reads the settings kept
    when it was published, a cycle not published yet the settings in force. When the campuses of the year kept different
    settings (edited between two publishes), the standard share and the allowed deviation of each level are weighted by
    the rated people of each campus (CR-027 mục 4, D1)."""
    cycles = {r.cycle.id: r.cycle for r in rows}
    guides = {cid: snapshot.guideline(db, c) for cid, c in cycles.items()}
    distinct = {tuple((g['level_code'], g['standard_share'], g['tolerance']) for g in guide) for guide in guides.values()}
    if len(distinct) <= 1:
        return next(iter(guides.values()), None) or snapshot.guideline(db, None)
    weight = {cid: sum(1 for r in rows if r.cycle.id == cid and _rated(r)) for cid in guides}
    if not any(weight.values()):
        weight = dict.fromkeys(guides, 1)
    total = sum(weight.values())
    by_level = {cid: {g['level_code']: g for g in guide} for cid, guide in guides.items()}
    return [{'level_code': code, **{key: sum(by_level[cid][code][key] * n for cid, n in weight.items()) / total
                                     for key in ('standard_share', 'tolerance')}} for code in calc.ORDER]


def series(rows, guideline):
    rated = [r for r in rows if _rated(r)]
    before = calc.distribution([r.sheet.pre_norm_level for r in rated], guideline)
    visible = [r for r in rated if r.sheet.status == 'Published' or r.role == 'CHR']
    has_after = any(r.sheet.final_level for r in visible)
    after = calc.distribution([r.sheet.final_level or r.sheet.pre_norm_level for r in visible], guideline) if has_after else None
    return before, after


def _distribution(title, before, after):
    return table(title, ('Mức', 'Ideal (Standard) %', 'Số nhân viên Actual', 'Actual (Pre Norm) %', 'Số nhân viên Final',
                         'Final (Post Norm) %'),
                 ([b['level_code'], b['standard_share'] * 100, b['count'], b['share'] * 100,
                   a['count'] if a else None, a['share'] * 100 if a else None]
                  for b, a in zip(before, after or [None] * len(before), strict=True)))


def alerts(rows, guideline, label):
    before, after = series(rows, guideline)
    return [[label, line, data['level_code'], data['expected_people'], data['standard_share'] * 100,
             data['count'], data['share'] * 100, data['deviation'] * 100]
            for line, distributions in (('Final (Post Norm)', after or []), ('Actual (Pre Norm)', before))
            for data in distributions if data['warn']]


def d7(db, scope: Scope, rows, all_rows, year, compare_year, filters):
    guide = guideline_of(db, all_rows)
    charts = [_distribution(f'Phân bố {year}', *series(rows, guide))]
    warnings = alerts(all_rows, guide, year)
    if compare_year is not None and compare_year != year:
        comparison = scope.entries(compare_year, 'D7')
        visible = [r for r in comparison if matches(db, r, filters, 'D7')]
        old_guide = guideline_of(db, comparison)
        charts.append(_distribution(f'Phân bố {compare_year}', *series(visible, old_guide)))
        warnings.extend(alerts(comparison, old_guide, compare_year))
    warning_title = ('Cảnh báo lệch guideline toàn chu kỳ' if 'CHR' in scope.roles
                     else 'Cảnh báo lệch guideline trong phạm vi được xem')
    charts.append(table(warning_title, ('Năm', 'Đường', 'Mức', 'Ideal (nhân viên)', 'Ideal (%)',
                                        'Thực tế (nhân viên)', 'Thực tế (%)', 'Lệch (điểm phần trăm)'), warnings))
    return charts


def d10(db, scope: Scope, rows, cycles, filters):
    changes, activity = [], []
    by_cycle = defaultdict(dict)
    for row in rows:
        by_cycle[row.cycle.id][row.sheet.emp_code] = row
    for cycle in cycles:
        if 'CHR' not in scope.roles and not scope.campus_published(cycle):
            continue
        if filters.org and filters.org != cycle.org_code:
            continue
        people = by_cycle[cycle.id]
        include_pool = bool(people) or not any((filters.department, filters.l1, filters.category, filters.employee))
        rounds = [a for a in history.rows(db, cycle)
                  if a['target'] in people or (a['scope_type'] == pool.POOL and include_pool)]
        for a in rounds:
            activity.append([cycle.org_code, a['target'], a['target_name'], a['round_no'], a['level_code'],
                             a['status'], a['note'], a['by'], a['at']])
        for record in pool.records(db, cycle):
            target = record.pool_or_emp
            if record.scope_type == pool.POOL and include_pool:
                members = [r for r in people.values() if r.sheet.final_level and r.sheet.pre_norm_level]
                org = db.get(OrgUnit, target)
                target_name = org.org_name if org else target
            elif target in people:
                r = people[target]
                members = [r] if r.sheet.final_level and r.sheet.pre_norm_level else []
                target_name = r.employee.full_name
            else:
                continue
            delta = [calc.POINTS[r.sheet.final_level] - calc.POINTS[r.sheet.pre_norm_level] for r in members]
            changes.append([cycle.org_code, target_name, record.level_code, sum(d > 0 for d in delta),
                            sum(d < 0 for d in delta), record.reason, display_name(db, record.applied_by)])
    return [table('Mức áp dụng và tác động', ('Campus', 'Campus / nhân viên', 'Mức', 'Lên mức', 'Xuống mức', 'Lý do',
                                               'Người thực hiện'), changes),
            table('Lịch sử áp mức', ('Campus', 'Mã', 'Campus / nhân viên', 'Vòng', 'Mức', 'Trạng thái', 'Lý do',
                                    'Người thực hiện', 'Thời điểm'), activity)]
