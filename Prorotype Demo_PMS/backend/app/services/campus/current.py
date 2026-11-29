"""Change the bản đang dùng of a campus in a cycle (BR-39.2, v19: only when the Campus HR presses Apply, also for an
approved request, decision 0022 B2). One place writes it:
a new campus_snapshot with the full content, override_lines = items where it differs from the bản gốc version
(BR-40.1), and the campus rubrics in rubric_line scope = campus (design 02 §3; rubric kept in one place).
An earlier campus part that stops (Apply nguyên bản gốc, follow a new version) leaves its snapshots and requests:
history is kept (DR-07)."""
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.core import state_machine
from app.core.context import Actor
from app.data.campus_tables import CampusSnapshot
from app.data.config_tables import AppraisalCycle
from app.data.template_tables import CampusTemplate, RubricLine
from app.services.campus import items, state
from app.services.template import rubric
from app.services.template.weights import dec

RUBRIC_ENTITY = 'Rubric'


class _RubricState:
    """Status holder of one campus rubric for the state machine (entity Rubric, statuses.yaml)."""
    def __init__(self, status: str):
        self.status = status


def _decimal_level(lv: dict) -> dict:
    return {**lv, 'range_from': None if lv['range_from'] is None else dec(lv['range_from']),
            'range_to': None if lv['range_to'] is None else dec(lv['range_to'])}


def _write_rubrics(db: Session, ct: CampusTemplate, content: dict, base: dict, keys: list[str]) -> None:
    db.execute(delete(RubricLine).where(RubricLine.template_code == ct.template_code, RubricLine.scope == ct.org_code))
    pairs, base_pairs = items.kpis(content), items.kpis(base)
    for key in keys:
        kind, code = key.split(':', 1)
        if kind != 'rubric' and not (kind == 'kpi' and code not in base_pairs and code in pairs):
            continue                                       # rubric of a KPI the campus changed, or of a KPI it added
        levels = pairs[code][1]['rubric']
        dft = base_pairs[code][1]['rubric'] if code in base_pairs else levels
        for lv, d in zip(levels, dft, strict=True):
            x = _decimal_level(lv)
            fr, fd = rubric.flags(x, _decimal_level(d))
            db.add(RubricLine(template_code=ct.template_code, kpi_code=code, scope=ct.org_code, level_code=lv['level_code'],
                              enabled=lv['enabled'], range_from=x['range_from'], range_to=x['range_to'],
                              description=lv['description'], is_default_range=fr, is_default_desc=fd))


def set_current(db: Session, actor: Actor, ct: CampusTemplate, content: dict, base_version: int, reason: str,
                approved_by_chr: bool = False) -> CampusSnapshot:
    """Make `content` (a bản gốc version base_version with some campus items) the bản đang dùng of the campus."""
    base = state.version(db, ct.template_code, base_version)
    before = set(state.part_keys(ct)) if ct.base_version == base_version else set()
    keys = items.campus_part(items.diff(base, content))
    pairs = items.kpis(content)
    for key in keys:
        kind, code = key.split(':', 1)
        if kind == 'rubric':
            pairs[code][1]['campus_rubric'] = 'Customized'
            if approved_by_chr and key not in before:      # Default → Customized when the approved version is Applied (BR-06.2)
                state_machine.transition(db, RUBRIC_ENTITY, _RubricState('Default'), f'{ct.template_code}/{ct.org_code}/{code}',
                                         'apply_campus_version', actor, 'CAHR')
    for code, (_, p) in pairs.items():
        if f'rubric:{code}' not in keys:
            p.pop('campus_rubric', None)
    items.refresh(content)
    _write_rubrics(db, ct, content, base, keys)
    cycle = db.get(AppraisalCycle, ct.cycle_id).cycle_code         # History says which cycle (review CR020_1 F5)
    snap = CampusSnapshot(template_code=ct.template_code, org_code=ct.org_code, base_version=base_version, content=content,
                          reason=f'{reason} ({cycle})')
    db.add(snap)
    db.flush()
    ct.current_snapshot_id, ct.base_version = snap.id, base_version
    ct.override_lines = [{'key': k, 'item': items.label(content, base, k), 'value': items.value(content, base, k)} for k in keys]
    from app.services.goal import reapply  # INC-5: goal sheets of this template at the campus follow (BR-39.4)
    reapply.on_current_change(db, ct, snap)
    return snap
