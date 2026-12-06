"""Tabular report data shared by the UI and Excel."""
from decimal import Decimal

from app.services.rating.score import q6

PERSON = ('Mã nhân viên', 'Nhân viên', 'Campus')


def table(title, columns, rows):
    return {'title': title, 'columns': columns, 'rows': list(rows)}


def metric(label, value, report=None, note=None):
    return {'label': label, 'value': value, 'report': report, 'note': note}


def avg(values):
    return q6(sum(values, Decimal(0)) / len(values)) if values else None


def percent(count, total):
    return q6(Decimal(count) * 100 / total) if total else None


def person(row):
    return [row.employee.emp_code, row.employee.full_name, row.cycle.org_code]
