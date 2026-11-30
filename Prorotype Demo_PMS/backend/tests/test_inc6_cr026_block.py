"""INC-6 CR-026: the Mid-Year block gives each KPI its rubric status, Default or Customized (decision 0028 B3), taken from the
rubric the goal line keeps (BR-39.1: the same flags the template screen uses, no new column); each KRA its description
from the library (decision 0028 C4, like the KPI); and a code for the kind of line above the block (`banner_kind`), so the
frontend never recognises a line by its words."""
import datetime as dt

from inc6_helpers import EMP_039, block, go, kpis, login, open_mid_year
from sqlalchemy import select

from app.data.goal_tables import GoalLine, GoalSheet
from app.data.library_tables import Kra
from app.data.template_tables import TemplateKpiLine
from app.services.template import rubric

GS = 'GS-2026-039'


def _levels_with(line: GoalLine, **flags) -> list[dict]:
    """The rubric of a goal line with some flags of the first level changed (a new list, so the change is saved)."""
    return [{**lv, **(flags if i == 0 else {})} for i, lv in enumerate(line.rubric)]


def test_each_kpi_has_its_rubric_status_default_or_customized(client, db):
    open_mid_year(db, dt.date(2026, 6, 10))
    lines = {x.kpi_code: x for x in db.scalars(select(GoalLine).where(GoalLine.goal_sheet_id == GS))}
    one, other, third = list(lines)[:3]
    lines[one].rubric = [{**lv, 'is_default_range': 'Y', 'is_default_desc': 'Y'} for lv in lines[one].rubric]
    lines[other].rubric = _levels_with(lines[other], is_default_range='Y', is_default_desc='N')       # a description changed
    lines[third].rubric = _levels_with(lines[third], is_default_range='N', is_default_desc='Y')       # a range changed
    db.flush()
    got = {code: p['rubric_status'] for code, p in kpis(block(client, login(client, EMP_039), GS)).items()}
    assert (got[one], got[other], got[third]) == ('Default', 'Customized', 'Customized')
    assert set(got.values()) <= {'Default', 'Customized'}


def test_the_status_is_the_one_of_the_template_line_the_goal_line_came_from(client, db):
    """Sample data: the flags kept on the goal line say what the template line said when the goal sheet was made."""
    open_mid_year(db, dt.date(2026, 6, 10))
    gs = db.get(GoalSheet, GS)
    from_template = dict(db.execute(select(TemplateKpiLine.kpi_code, TemplateKpiLine.rubric_status)
                                    .where(TemplateKpiLine.template_code == gs.template_code)).all())
    got = {code: p['rubric_status'] for code, p in kpis(block(client, login(client, EMP_039), GS)).items()}
    assert got and got == {code: from_template[code] for code in got}


def test_the_rule_of_the_status_is_the_one_of_the_template_screen():
    class Level:                                    # a rubric line as the template tables keep it
        def __init__(self, rng: str, desc: str):
            self.is_default_range, self.is_default_desc = rng, desc

    same = [{'is_default_range': 'Y', 'is_default_desc': 'Y'}] * 10
    changed = [*same[:9], {'is_default_range': 'Y', 'is_default_desc': 'N'}]
    for levels in (same, changed):
        assert rubric.status_of_levels(levels) == rubric.status_of([Level(x['is_default_range'], x['is_default_desc']) for x in levels])
    assert rubric.status_of_levels(same) == 'Default' and rubric.status_of_levels(changed) == 'Customized'


def test_each_kra_has_the_description_the_library_has_now(client, db):
    """Like the KPI description (decision 0028 C4): read from the library, with its format; empty stays null."""
    open_mid_year(db, dt.date(2026, 6, 10))
    first = block(client, login(client, EMP_039), GS)['kras']
    assert first and all('kra_description' in k for k in first)
    db.get(Kra, first[0]['kra_code']).description = '<p>Chất lượng <strong>dạy và học</strong> trong lớp.</p>'
    if len(first) > 1:
        db.get(Kra, first[1]['kra_code']).description = None
    db.flush()
    got = block(client, login(client, EMP_039), GS)['kras']
    assert got[0]['kra_description'] == '<p>Chất lượng <strong>dạy và học</strong> trong lớp.</p>'
    if len(got) > 1:
        assert got[1]['kra_description'] is None
    assert [k['kra_description'] for k in got[2:]] == [db.get(Kra, k['kra_code']).description for k in got[2:]]


def test_the_line_above_the_block_has_a_kind_the_frontend_can_trust(client, db):
    """Five kinds: not_open, goal_first, deadlines, closed, exception. The words stay for the reader; the code is for the screen."""
    def line(who: str, gs_id: str) -> tuple[str | None, str | None]:
        b = block(client, login(client, who), gs_id)
        return b['banner_kind'], b['banner']

    open_mid_year(db, dt.date(2026, 5, 31))
    assert line(EMP_039, GS) == ('not_open', 'Mid-Year mở từ 01/06/2026')
    go(db, dt.date(2026, 6, 10))
    kind, text = line(EMP_039, GS)
    assert kind == 'deadlines' and text.startswith('Hạn tự đánh giá')
    kind, text = line('tram.ln.032@growthgroup.demo', 'GS-2026-032')                       # goals not submitted yet
    assert kind == 'goal_first' and text.startswith('Nộp mục tiêu ở menu 3')
    go(db, dt.date(2026, 8, 5))                                                              # closed 31/07, comments open
    assert line(EMP_039, GS) == ('closed', 'Mid-Year đã đóng ngày 31/07/2026 · Comment mở tới hết 30/09/2026')
    go(db, dt.date(2026, 10, 2))                                                             # Year-End: comments locked
    assert line(EMP_039, GS) == ('closed', 'Mid-Year đã đóng ngày 31/07/2026 · Comment đã khóa từ 01/10/2026')
    db.get(GoalSheet, GS).status = 'Exception'
    db.flush()
    assert line(EMP_039, GS) == ('exception', 'Goal sheet Exception chưa có mục tiêu: không có Mid-Year')
