"""One work tab and, where applicable, one personal tab (docx Table 3, DR-36)."""
from collections import Counter

from sqlalchemy import select

from app.core import actions
from app.core.context import Actor
from app.core.scope import employee_filter
from app.core.visibility import YE_AFTER_L1
from app.data.org_tables import Employee
from app.data.template_tables import Template
from app.services.access.hr_people import campuses_in_charge
from app.services.dashboard import distribution, progress, ratings, templates
from app.services.dashboard.scope import REPORTS, Filters, Scope, available_years
from app.services.dashboard.tables import metric, table
from app.services.goal import build, goal_actions
from app.services.midyear import my_actions
from app.services.normalization import pool
from app.services.yearend import talk, window, ye_actions

LABELS = {'CHR': 'Corporate HR', 'CAHR': 'Campus HR', 'L1': 'L1 Manager', 'EMP': 'Của tôi'}
SHORTCUTS = {
    'CHR': ('D1', 'D2', 'D3', 'D5', 'D6', 'D7', 'D8', 'D10'),
    'CAHR': ('D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8', 'D9', 'D10'),
    'L1': ('D1', 'D4', 'D5', 'D7', 'D9'),
    'EMP': ('D9',),
}
DEADLINES = {'Active': 'goal_deadline', 'Goal Setting': 'goal_deadline', 'Mid-Year': 'my_l1_due',
             'Year-End': 'ye_l1_due', 'Normalization': 'publish_start'}


def links(scope, cycles, ids):
    return [{'id': code, 'title': REPORTS[code][0]} for code in ids if scope.can_open(code, cycles)]


def phase(cycle, day, due=None, report='D1'):
    deadline = due or getattr(cycle, DEADLINES.get(cycle.status, 'end_date'))
    note = (f'{(deadline - day).days} ngày đến hạn · {deadline:%d/%m/%Y}' if deadline >= day
            else f'Hạn {deadline:%d/%m/%Y}')
    return metric(f'Giai đoạn · {cycle.org_code}', cycle.status, report, None if cycle.status in ('Closed', 'Published') else note)


def task(label, count, path):
    return {'label': label, 'count': count, 'path': path}


def people_tasks(db, actor, rows, day, role):
    counters = Counter()
    for r in rows:
        g = r.sheet
        if not g.goal_sheet_id:
            continue
        rel = goal_actions.relations(db, actor, g)
        allowed = actions.allowed_actions(db, actor, goal_actions.SHEET_ALL, g, rel)
        my = actions.allowed_actions(db, actor, my_actions.ALL, g, rel)
        ye = actions.allowed_actions(db, actor, ye_actions.ALL, g, rel)
        counters.update(allowed)
        counters.update(f'my_{name}' for name in my)
        counters.update(f'ye_{name}' for name in ye)
        if role == 'CAHR' and g.resubmit_due and g.goal_submitted_at is None:
            counters['resubmit'] += 1
        if role in ('CAHR', 'CHR', 'L1') and 'talk_hr' in ye:
            thread = talk.of_sheet(db, g)
            if thread and thread[-1].from_emp_code != actor.emp_code:
                counters['talk'] += 1
        if progress.overdue(r, day):
            counters['overdue'] += 1
    if role == 'EMP':
        return [task('Nộp mục tiêu', counters['submit'], '/goal-setting'),
                task('Tự đánh giá Mid-Year', counters['my_save_self'], '/my-review'),
                task('Tự đánh giá Year-End', counters['ye_save_self'], '/my-review'),
                task('Comment Mid-Year', counters['my_comment'], '/my-review')]
    if role == 'L1':
        return [task('Xem tự đánh giá và đánh giá Mid-Year', counters['my_save_l1'], '/team-review'),
                task('Xem tự đánh giá và đánh giá Year-End', counters['ye_save_l1'], '/team-review'),
                task('Trả lời trao đổi với HR', counters['talk'], '/team-review')]
    items = [task('Trả lời trao đổi Year-End', counters['talk'], '/goal-setting')]
    if role == 'CAHR':
        items.extend([task('Nhắc nộp lại mục tiêu', counters['resubmit'], '/goal-setting'),
                      task('Xem nhân viên trễ hạn', counters['overdue'], '/dashboard/reports/D1'),
                      task('Gia hạn tự đánh giá Year-End', counters['extend_ye_self'], '/goal-setting'),
                      task('Comment Mid-Year', counters['my_comment'], '/goal-setting')])
    return items


def hr_summary(db, actor, cycles, rows, role, day):
    local, requests = templates.campus_data(db, cycles)
    stats = Counter(t.status for t in local)
    exceptions = Counter(r.sheet.exception_reason for r in rows)
    tasks, metrics = [], []
    if role == 'CHR':
        ready = sum(c.status == 'Normalization' and not pool.split(db, c)['waiting'] for c in cycles)
        revoked = len(list(db.scalars(select(Template)
                                     .where(Template.status == 'Revoked').with_only_columns(Template.template_code))))
        waiting = [r for r in requests if r.status == 'Waiting Approval']
        priority = set(campuses_in_charge(db, actor.emp_code))
        pending = len(waiting)
        in_charge = sum(r.org_code in priority for r in waiting)
        metrics.extend([metric('Yêu cầu đang chờ duyệt', pending, 'D3'), metric('Template đã Revoke', revoked, 'D3'),
                        metric('Nhân viên chưa có template', exceptions['no_template'], 'D2'),
                        metric('Campus sẵn sàng chuẩn hóa', ready, 'D10')])
        tasks.extend([task('Duyệt yêu cầu của campus phụ trách', in_charge, '/library/templates'),
                      task('Duyệt yêu cầu của campus khác', pending - in_charge, '/library/templates'),
                      task('Publish lại template', revoked, '/library/templates'),
                      task('Bổ sung template còn thiếu', exceptions['no_template'], '/library/templates'),
                      task('Chuẩn hóa và công bố', ready, '/normalization')])
    else:
        for status in ('New', 'Approved', 'Rejected'):
            metrics.append(metric(f'Template · {status}', stats[status], 'D3'))
        metrics.append(metric('Ngoại lệ giao mục tiêu', sum(n for code, n in exceptions.items() if code), 'D2'))
        metrics.extend(metric(f'Cửa sổ điều chỉnh · {c.org_code}', max(0, (c.goal_lock_date - day).days), 'D2', 'Ngày còn lại')
                       for c in cycles if c.goal_lock_date)
        tasks.extend([task('Xử lý template New và Approved', stats['New'] + stats['Approved'], '/library/templates'),
                      task('Xử lý ngoại lệ giao mục tiêu', sum(n for code, n in exceptions.items() if code), '/goal-setting')])
    return metrics, tasks


def employee_summary(db, rows, day):
    metrics, kras = [], []
    for r in rows:
        gs, c = r.sheet, r.cycle
        metrics.extend([phase(c, day, window.due(c, gs) if c.status == 'Year-End' else None, 'D9'),
                        metric('Trạng thái goal sheet', gs.status, 'D9'),
                        metric('Tự đánh giá Year-End', 'Đã nộp' if progress.flags(gs)[4] else 'Chưa nộp', 'D9')])
        if gs.self_ext_by:
            metrics.append(metric('Hạn gia hạn', gs.self_due_date, 'D9'))
        weights = {x.kra_code: (x.kra_name, x.kra_weight) for x in build.lines(db, gs)}
        kras.extend([key, *data] for key, data in weights.items())
    results = [t for t in ratings.history(db, rows) if t['rows']]
    return metrics, [table('KRA của tôi', ('Mã KRA', 'KRA', 'Trọng số (%)'), kras), *results]


def overview(db, actor, roles, year, day):
    scope = Scope(db, actor, roles)
    cycles = [c for c in pool.cycles_of_year(db, year) if c.status != 'Draft']
    lead = next((role for role in SHORTCUTS if role in roles), None)
    tabs = []
    for role in dict.fromkeys(r for r in (lead, 'EMP') if r in roles):
        # Task action guards use the same role as the tab (DR-36).
        tab_actor = Actor(actor.emp_code, frozenset({role}), actor.username, actor.org_code)
        tab_scope = Scope(db, tab_actor, {role})
        rows = tab_scope.entries(year, 'D9' if role == 'EMP' else 'D1')
        tasks = people_tasks(db, tab_actor, rows, day, role)
        if role == 'EMP':
            metrics, tables = employee_summary(db, rows, day)
        else:
            scoped_cycles = [c for c in cycles if role == 'CHR' or c.org_code in tab_scope.campuses
                             or any(r.cycle.id == c.id for r in rows)]
            metrics = [phase(c, day) for c in scoped_cycles] + progress.measures(rows)
            tables = progress.d1(db, rows, day)[1:]
            dist_rows = tab_scope.entries(year, 'D7')
            d7 = distribution.d7(db, tab_scope, dist_rows, dist_rows, year, None, Filters())
            tables.extend(d7)
            if role in ('CAHR', 'CHR'):
                hr_metrics, hr_tasks = hr_summary(db, tab_actor, scoped_cycles, rows, role, day)
                metrics.extend(hr_metrics)
                tasks = hr_tasks + tasks
            if role == 'L1':
                reports = list(db.scalars(select(Employee.emp_code).where(employee_filter(db, actor, 'team'))))
                pending = [r for r in rows if progress.flags(r.sheet)[4] and r.sheet.status not in YE_AFTER_L1]
                my_waiting = sum(r.sheet.my_self_submitted_at is not None and r.sheet.my_l1_submitted_at is None
                                 and r.cycle.status == 'Mid-Year' for r in rows)
                deadlines = [window.l1_last(db, r.cycle) for r in pending]
                due_note = f'Hạn tối đa gần nhất {min(deadlines):%d/%m/%Y}' if deadlines else None
                metrics.extend([metric('Direct report', len(reports), 'D1'),
                                metric('Bản tự đánh giá chờ xem', my_waiting + len(pending), 'D1'),
                                metric('Chờ L1 đánh giá Year-End', len(pending), 'D4', due_note),
                                metric('Đang gia hạn tự đánh giá', sum(t[5] for t in progress.d4(rows, day)[0]['rows']), 'D4')])
                tables.extend(ratings.differences(db, rows)[:1])
        tabs.append({'role': role, 'label': LABELS[role], 'metrics': metrics, 'tasks': [t for t in tasks if t['count']],
                     'tables': tables, 'reports': links(tab_scope, cycles, SHORTCUTS[role])})
    return {'year': year, 'years': available_years(db), 'tabs': tabs, 'reports': links(scope, cycles, REPORTS)}
