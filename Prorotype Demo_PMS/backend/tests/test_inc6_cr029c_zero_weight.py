"""CR-029 vòng 3 (decision 0032 F1; review G4.6 F1): a goal sheet never has a KRA or KPI line of weight 0%. Since docs v26
no KRA or KPI of a template is 0% (BR-02.1, DR-10 refuse it on save, tests of INC-3), every KRA - KPI is given (BR-02.5),
and the database refuses a 0% goal line from any other path (CHECK ck_goal_line_weight_above_zero). So Kết quả Mid-Year
never waits for a line nobody rates. A 0% line of older data is still skipped by build.lines_of and result.view (safety
net, tests of INC-5 and test_inc6_cr029c_formula.py). The BR / DR markers stay in the files of their owners (tools/rtm.py).

Example: after S-MYCLOSE2026 Cao Minh Quân (EMP-022, C01, GS-2026-022) has his 11 KPI, every one rated by both sides, and
his Mid-Year level is 3A "Đạt kỳ vọng"."""
from decimal import Decimal

import pytest
from inc6_helpers import CAHR_C01, block, login
from sqlalchemy import delete, insert, select, update
from sqlalchemy.exc import IntegrityError

from app.data.goal_tables import GoalLine, GoalSheet
from app.scenarios.inc6_midyear import close_2026
from app.scenarios.midyear_steps import sheet

CHECK = 'ck_goal_line_weight_above_zero'


@pytest.mark.br('BR-47.4')
def test_every_line_weighs_and_the_mid_year_level_comes_after_the_close(client, db):
    close_2026(db)                                                                  # S-MYCLOSE2026: both sides submitted
    q = select(GoalLine).join(GoalSheet, GoalSheet.goal_sheet_id == GoalLine.goal_sheet_id).where(GoalSheet.cycle_code == 'CYC-2026')
    every = list(db.scalars(q))
    assert len(every) > 100 and all(x.kra_weight > 0 and x.weight_in_kra > 0 for x in every)
    gs = sheet(db, 'EMP-022')
    got = [x for x in every if x.goal_sheet_id == gs.goal_sheet_id]
    assert len(got) == 11 and all(x.my_self_level and x.my_l1_level for x in got)
    r = block(client, login(client, CAHR_C01), gs.goal_sheet_id)['result']
    assert (r['self_level'], r['l1_level'], r['level'], r['label']) == ('3A', '3A', '3A', 'Đạt kỳ vọng')   # 6,222
    by = {k['kra_code']: (k['self'], k['l1'], k['level']) for k in r['kras']}
    assert by == {'KRA-01': ('3A', '3A', '3A'), 'KRA-02': ('2B', '2B', '2B'), 'KRA-03': ('2B', '2B', '2B'),
                  'KRA-04': ('3A', '4B', '4A'), 'KRA-09': ('3A', '2B', '3A')}


def test_the_database_refuses_a_zero_weight_goal_line(db):
    gl = db.scalars(select(GoalLine).order_by(GoalLine.goal_sheet_id, GoalLine.kpi_code)).first()   # a line of the 2025 seed
    key = (GoalLine.goal_sheet_id == gl.goal_sheet_id, GoalLine.kpi_code == gl.kpi_code)
    for field in ('kra_weight', 'weight_in_kra'):                                  # an update to 0% (sync, re-apply, a bug)
        with pytest.raises(IntegrityError, match=CHECK), db.begin_nested():
            db.execute(update(GoalLine).where(*key).values({field: 0}).execution_options(synchronize_session=False))
    row = {c.name: getattr(gl, c.key) for c in GoalLine.__table__.columns}
    with pytest.raises(IntegrityError, match=CHECK), db.begin_nested():            # a new line at 0%
        db.execute(delete(GoalLine).where(*key).execution_options(synchronize_session=False))
        db.execute(insert(GoalLine).values({**row, 'weight_in_kra': Decimal(0)}))
    assert db.scalar(select(GoalLine.weight_in_kra).where(*key)) == gl.weight_in_kra > 0     # nothing changed
