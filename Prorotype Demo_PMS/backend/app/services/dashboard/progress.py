"""Goal assignment and cycle progress (D1, D2, D4, BR-45.5)."""
from collections import Counter, defaultdict

from app.core.visibility import YE_AFTER_L1, YE_AFTER_SELF
from app.services.dashboard.scope import l1_key
from app.services.dashboard.tables import PERSON, metric, percent, person, table
from app.services.goal.match import RESULT_LABEL
from app.services.org.people import display_name
from app.services.yearend.window import due

STEPS = ('Giao mục tiêu', 'Nộp mục tiêu', 'Tự đánh giá Mid-Year', 'L1 đánh giá Mid-Year',
         'Tự đánh giá Year-End', 'L1 đánh giá Year-End', 'Chuẩn hóa', 'Công bố')


def flags(gs):
    return (gs.template_code is not None, gs.goal_submitted_at is not None, gs.my_self_submitted_at is not None,
            gs.my_l1_submitted_at is not None, gs.status in YE_AFTER_SELF and gs.self_missing != 'Y',
            gs.status in YE_AFTER_L1, gs.status in ('Normalized', 'Published'), gs.status == 'Published')


def measures(rows):
    n = len(rows)
    return [metric(label, f'{percent(count, n)}%' if n else None, 'D1', f'{count}/{n} nhân viên')
            for label, count in zip(STEPS, counts(rows), strict=True)]


def counts(rows):
    return [sum(col) for col in zip(*(flags(r.sheet) for r in rows), strict=True)] if rows else [0] * len(STEPS)


def overdue(row, day):
    gs, c = row.sheet, row.cycle
    dates = (None, gs.resubmit_due or gs.goal_due or c.goal_deadline, c.my_self_due, c.my_l1_due,
             due(c, gs), c.ye_l1_due, None, None)
    return ', '.join(label for label, done, deadline in zip(STEPS, flags(gs), dates, strict=True)
                     if not done and deadline and day > deadline)


def d1(db, rows, day):
    groups = defaultdict(list)
    late = Counter()
    people = []
    for row in rows:
        gs, e = row.sheet, row.employee
        live_rater = l1_key(db, row, 'D1')
        delays = overdue(row, day)
        for label, code in (('Campus', row.cycle.org_code), ('Phòng ban', e.dept_code), ('L1', live_rater)):
            groups[(label, code)].append(row)
            if delays and code:
                late[label, code] += 1
        rater_name = display_name(db, live_rater) if live_rater else 'Chưa có người đánh giá'
        people.append([*person(row), e.dept_code, rater_name, gs.status,
                       delays or None, gs.my_incomplete == 'Y', gs.l1_missing == 'Y'])
    issues = [
        ['Mid-Year chưa hoàn tất', sum(r.sheet.my_incomplete == 'Y' for r in rows)],
        ['Thiếu L1 rating', sum(r.sheet.l1_missing == 'Y' for r in rows)],
        ['Chưa có người đánh giá', sum(r[4] == 'Chưa có người đánh giá' for r in people)],
    ]
    return [table('Phễu tiến độ', ('Giai đoạn', 'Hoàn thành', 'Tổng', 'Tỷ lệ (%)'),
                  ([label, n, len(rows), percent(n, len(rows))] for label, n in zip(STEPS, counts(rows), strict=True))),
            table('Tiến độ theo nhóm (%)', ('Nhóm', 'Mã', 'Số nhân viên', *STEPS),
                  ([label, code, len(items), *[percent(n, len(items)) for n in counts(items)]]
                   for (label, code), items in groups.items())),
            table('Nhóm có nhân viên trễ hạn', ('Nhóm', 'Mã', 'Số nhân viên trễ hạn'),
                  ([group, code, total] for (group, code), total in late.most_common())),
            table('Ngoại lệ đánh giá', ('Cờ', 'Số goal sheet'), issues),
            table('Tiến độ từng nhân viên', (*PERSON, 'Phòng ban', 'Người đánh giá', 'Trạng thái', 'Trễ hạn',
                                              'Mid-Year chưa hoàn tất', 'Thiếu L1 rating'), people)]


def d2(rows):
    grouped = defaultdict(Counter)
    pending = []
    for row in rows:
        gs = row.sheet
        counter = grouped[row.designation.name_en]
        counter['assigned'] += gs.template_code is not None
        counter['submitted'] += gs.goal_submitted_at is not None
        counter['resubmit'] += bool(gs.reapplied_at and gs.resubmit_due and gs.goal_submitted_at is None)
        if gs.exception_reason:
            counter[gs.exception_reason] += 1
        if gs.exception_reason or gs.goal_submitted_at is None:
            pending.append([*person(row), row.designation.name_en, gs.template_code, gs.resubmit_due,
                            RESULT_LABEL.get(gs.exception_reason, gs.status) if gs.exception_reason else gs.status])
    keys = ('assigned', 'submitted', 'no_template', 'multiple_templates', 'resubmit')
    return [table('Tổng hợp theo chức danh', ('Chức danh', 'Đã giao', 'Đã nộp', 'Chưa có template', 'Trùng template',
                                             'Chờ nộp lại'),
                  ([name, *[n[k] for k in keys]] for name, n in sorted(grouped.items()))),
            table('Danh sách cần xử lý', (*PERSON, 'Chức danh', 'Template', 'Hạn nộp lại', 'Trạng thái'), pending)]


def d4(rows, day):
    result = []
    for row in rows:
        gs = row.sheet
        finished = flags(gs)[4]
        extended = bool(gs.self_ext_by and gs.self_due_date and day <= gs.self_due_date and not finished
                        and gs.self_missing != 'Y')
        result.append([*person(row), due(row.cycle, gs), finished, extended, gs.self_ext_reason, gs.self_missing == 'Y'])
    return [table('Tình trạng tự đánh giá Year-End', (*PERSON, 'Hạn tự đánh giá', 'Đã nộp', 'Đang gia hạn',
                                                     'Lý do gia hạn', 'Quá hạn, tính 5B'), result)]
