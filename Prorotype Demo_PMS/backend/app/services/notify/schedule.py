"""Reminder days of a 'reminder' type: due date + each offset of its 8.4 setting (negative = before the due date).
Pure functions; the increment that owns a reminder (INC-5 .. INC-7) calls is_reminder_day from its daily job."""
import datetime as dt


def reminder_days(due: dt.date, offsets: list[int] | None) -> list[dt.date]:
    return sorted({due + dt.timedelta(days=o) for o in offsets or []})


def is_reminder_day(due: dt.date, offsets: list[int] | None, today: dt.date) -> bool:
    return today in reminder_days(due, offsets)
