"""INC-2: the cycle moves through its stages on its own dates by the demo clock (statuses.yaml date_*), other planned
'from' dates do nothing (DR-21), Corporate HR is told once when normalization starts (DR-26, Q-09)."""
import datetime as dt

import pytest
from conftest import login
from inc2_helpers import CHR_ALL, CHR_C01, cycle, go, open_2026
from sqlalchemy import select

from app.data.system_tables import AuditLog


def _status(db) -> set[str]:
    return {cycle(db, 'CYC-2026', org).status for org in ('C01', 'C02', 'C03', 'C04', 'C05')}


@pytest.mark.req('TR-appraisal_cycle.date_my_start>mid_year', 'TR-appraisal_cycle.date_ye_start>year_end',
                 'TR-appraisal_cycle.date_norm_start>normalization')
@pytest.mark.br('DR-21')
def test_stages_follow_the_cycle_dates_only(db):
    open_2026(db)
    for day, expected in [(dt.date(2026, 5, 31), 'Active'), (dt.date(2026, 6, 1), 'Mid-Year'),
                          (dt.date(2026, 7, 16), 'Mid-Year'), (dt.date(2026, 9, 30), 'Mid-Year'),
                          (dt.date(2026, 10, 1), 'Year-End'), (dt.date(2026, 11, 1), 'Year-End'),
                          (dt.date(2026, 11, 30), 'Year-End'), (dt.date(2026, 12, 1), 'Normalization'),
                          (dt.date(2026, 12, 21), 'Normalization')]:
        go(db, day)
        assert _status(db) == {expected}, day
    log = db.scalars(select(AuditLog).where(AuditLog.entity == 'Appraisal Cycle', AuditLog.entity_key == 'CYC-2026 C01',
                                            AuditLog.actor_role == 'SYS').order_by(AuditLog.id)).all()
    assert [(a.event, a.biz_date) for a in log] == [('date_my_start', dt.date(2026, 6, 1)), ('date_ye_start', dt.date(2026, 10, 1)),
                                                     ('date_norm_start', dt.date(2026, 12, 1))]
    assert all(a.actor_emp is None for a in log)


@pytest.mark.req('TR-appraisal_cycle.date_my_start>mid_year')
def test_one_jump_of_the_clock_still_takes_every_step(db):
    open_2026(db)
    go(db, dt.date(2026, 12, 5))
    assert _status(db) == {'Normalization'}
    assert cycle(db, 'CYC-2025', 'C01').status == 'Closed'                     # closed cycles never move


@pytest.mark.br('DR-26@INC-2')
@pytest.mark.br('DR-43')
def test_normalization_start_told_once_to_corporate_hr(client, db):
    open_2026(db)
    go(db, dt.date(2026, 12, 10))
    bell = [n for n in client.get('/api/notifications', headers=login(client, CHR_C01)).json()
            if n['event_code'] == 'NORMALIZATION_START']
    assert [n['biz_date'] for n in bell] == ['2026-12-01'] and 'campus C01' in bell[0]['body']      # CR-033 K2: "campus", not "pool"
    everyone = [n for n in client.get('/api/notifications', headers=login(client, CHR_ALL)).json()
                if n['event_code'] == 'NORMALIZATION_START']
    assert len(everyone) == 5                                                  # in charge of every campus: one per cycle
