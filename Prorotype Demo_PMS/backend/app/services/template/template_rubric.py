"""Rubric chung of a template bản gốc (CR-011, decision 0011 A1, DR-47; BR-04.1, BR-06.1, BR-07.1).

- Made by the system with the template from sheet Rating_Scale (Rubric - → Default, actor System): 10 levels in % of
  target. The default rubric of each KPI line of the template comes from it (rubric.default_levels).
- Corporate HR edits it or resets a part of it (rubric_edit.py, template Draft / Revoked). Then every KPI line of the
  template whose rubric is still Default takes the new rubric chung (KPI Number: % × target) and stays Default. A KPI
  line Corporate HR customized, even one part, keeps its levels; only its 'still default' flags are compared again.
  Example TPL-AST: rubric chung 1A off, 1B from 110% → ACA-02, COM-02, COM-03, VB-04 follow; ACA-01 (own description)
  keeps 1A from 130%, and its range now counts as changed (Reset range takes 1A off, 1B from 110%).
- Status Default / Customized of the rubric chung compares with Rating_Scale and moves along entity Rubric of
  statuses.yaml (create_template, save_rubric_edit, reset_partial, reset_both), like the rubric of a KPI line.
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import state_machine
from app.core.context import SYSTEM, Actor
from app.data.library_tables import Kpi
from app.data.template_tables import Template, TemplateKpiLine, TemplateRubricLine
from app.services.template import rubric


class Status:
    """What the state machine moves: `.status` is template.rubric_status (the template's own status is another field)."""

    def __init__(self, t: Template):
        self.t = t

    @property
    def status(self) -> str | None:
        return self.t.rubric_status

    @status.setter
    def status(self, value: str) -> None:
        self.t.rubric_status = value


def key(code: str) -> str:
    return f'{code} (rubric chung)'


def write(db: Session, code: str, levels: list[dict]) -> list[TemplateRubricLine]:
    """Store the 10 levels; flags compare with Rating_Scale (for Reset To Default by part)."""
    have = {x.level_code: x for x in db.scalars(select(TemplateRubricLine).where(TemplateRubricLine.template_code == code))}
    out = []
    for lv, dft in zip(rubric.with_to(levels), rubric.scale_levels(db), strict=True):
        x = have.get(lv['level_code']) or TemplateRubricLine(template_code=code, level_code=lv['level_code'])
        x.enabled, x.range_from, x.range_to, x.description = lv['enabled'], lv['range_from'], lv['range_to'], lv['description'].strip()
        x.is_default_range, x.is_default_desc = rubric.flags({**lv, 'description': x.description}, dft)
        db.add(x)
        out.append(x)
    db.flush()
    return out


def generate(db: Session, t: Template) -> None:
    """BR-04.1, PM-07: rubric chung of a new template, before its KPI lines take their default rubric from it."""
    state_machine.transition(db, rubric.ENTITY, Status(t), key(t.template_code), 'create_template', SYSTEM, 'SYS')
    write(db, t.template_code, rubric.scale_levels(db))


def follow(db: Session, code: str) -> list[str]:
    """The rubric chung changed: KPI lines still Default take it. Returns the KPI codes that followed."""
    moved = []
    for line in db.scalars(select(TemplateKpiLine).where(TemplateKpiLine.template_code == code).order_by(TemplateKpiLine.id)):
        kpi = db.get(Kpi, line.kpi_code)
        dft = rubric.default_levels(db, code, kpi.progress_type, kpi.target)
        own = rubric.as_levels(rubric.lines_of(db, code, kpi.kpi_code))
        rubric.write(db, code, kpi.kpi_code, dft if line.rubric_status == 'Default' else own, dft)
        if line.rubric_status == 'Default':
            moved.append(kpi.kpi_code)
    return moved


def store(db: Session, actor: Actor, t: Template, levels: list[dict], event: str | None = None) -> None:
    """Corporate HR saved (or reset a part of) the rubric chung: status, then the KPI lines still Default follow."""
    new = rubric.status_of(write(db, t.template_code, levels))
    if event:                                                   # reset: always a step, even partial with no change
        state_machine.transition(db, rubric.ENTITY, Status(t), key(t.template_code), 'reset_both' if new == 'Default' else event,
                                 actor, 'CHR')
    elif new != t.rubric_status:
        state_machine.transition(db, rubric.ENTITY, Status(t), key(t.template_code),
                                 'save_rubric_edit' if new == 'Customized' else 'reset_both', actor, 'CHR')
    follow(db, t.template_code)
