"""Read-only Dashboard queries. Reports and downloads share this entry point."""
from app.services.dashboard import distribution, progress, ratings, templates
from app.services.dashboard.scope import REPORTS, l1_key, matches, report_scope
from app.services.normalization import pool

FILTERS = {
    'org': 'Campus', 'department': 'Phòng ban', 'l1': 'L1', 'category': 'Nhóm nhân sự', 'employee': 'Nhân viên',
}
DIMENSIONS = {
    'D1': ('org', 'department', 'l1'), 'D2': ('org',), 'D3': ('org',),
    'D4': ('org', 'department', 'l1'), 'D5': ('org', 'department', 'l1'), 'D6': ('org', 'l1'),
    'D7': ('org', 'department', 'category'), 'D8': ('org', 'department', 'category'),
    'D9': ('org', 'employee'), 'D10': ('org', 'employee'),
}


def option_groups(db, rows, report_id, campuses):
    options = {key: {} for key in DIMENSIONS[report_id]}
    for r in rows:
        emp = r.employee
        l1 = l1_key(db, r, report_id) if 'l1' in options else None
        values = {'org': (r.cycle.org_code, r.cycle.org_code), 'department': (emp.dept_code, emp.dept_code),
                  'l1': (l1, l1), 'category': (r.designation.employee_category, r.designation.employee_category),
                  'employee': (emp.emp_code, f'{emp.full_name} · {emp.emp_code}')}
        for key, group in options.items():
            value, label = values[key]
            if value:
                group[value] = label
    if 'org' in options:
        options['org'].update({code: code for code in campuses})
    return [{'key': key, 'label': FILTERS[key],
             'options': [{'value': value, 'label': label} for value, label in sorted(group.items())]}
            for key, group in options.items() if group]


def get_report(db, actor, roles, report_id, year, compare_year, filters, day):
    scoped = report_scope(db, actor, roles, report_id, year)
    cycles = [c for c in pool.cycles_of_year(db, year) if c.status != 'Draft']
    all_rows = scoped.entries(year, report_id)
    rows = [r for r in all_rows if matches(db, r, filters, report_id)]
    builders = {
        'D1': lambda: progress.d1(db, rows, day),
        'D2': lambda: progress.d2(rows),
        'D3': lambda: templates.d3(db, scoped, cycles, filters, day),
        'D4': lambda: progress.d4(rows, day),
        'D5': lambda: ratings.differences(db, rows),
        'D6': lambda: ratings.trends(db, rows, all_rows),
        'D7': lambda: distribution.d7(db, scoped, rows, all_rows, year, compare_year, filters),
        'D8': lambda: ratings.analysis(db, rows),
        'D9': lambda: ratings.history(db, rows, staff=bool(roles - {'EMP'})),
        'D10': lambda: distribution.d10(db, scoped, rows, cycles, filters),
    }
    campuses = (c.org_code for c in cycles if 'CHR' in roles or c.org_code in scoped.campuses)
    return {'id': report_id, 'title': REPORTS[report_id][0], 'year': year,
            'filters': option_groups(db, all_rows, report_id, campuses), 'tables': builders[report_id]()}
