"""New / Old of a goal sheet after its last re-apply (BR-39.4, docx 5.2 E): the lines it had before (previous bản đang
dùng) against the lines it has now. Old is what the employee had, not the bản gốc. Example TS-27.1: TPL-NAS v2 changed
the 3A description of OPS-01, so OPS-01 shows the rubric New on top and the Old rubric under it."""
from sqlalchemy.orm import Session

from app.data.campus_tables import CampusSnapshot
from app.data.goal_tables import GoalSheet
from app.services.campus import items
from app.services.goal import build

KIND_LABEL = {'kpi': 'Trọng số / KRA', 'rubric': 'Rubric', 'attr': 'Thuộc tính KPI'}


def of(db: Session, gs: GoalSheet) -> dict:
    """{kpis: {kpi_code: {kinds, old}}, kras: {kra_code: old weight or None}, removed_kpis: [...], removed_kras: [...]}"""
    empty = {'kpis': {}, 'kras': {}, 'removed_kpis': [], 'removed_kras': []}
    if not gs.previous_snapshot_id or not gs.source_snapshot_id:
        return empty
    old_c = db.get(CampusSnapshot, gs.previous_snapshot_id).content
    new_c = db.get(CampusSnapshot, gs.source_snapshot_id).content
    old_lines = {x['kpi_code']: x for x in build.lines_of(old_c)}
    new_lines = {x['kpi_code']: x for x in build.lines_of(new_c)}
    out = {**empty, 'kpis': {}, 'kras': {}}
    for key in items.diff(old_c, new_c):
        kind, code = key.split(':', 1)
        if kind == 'kra':
            old_k = items.kras(old_c).get(code)
            out['kras'][code] = old_k['kra_weight'] if old_k else None
            if code not in items.kras(new_c):
                out['removed_kras'].append({'kra_code': code, 'kra_name': old_k['kra_name'], 'kra_weight': old_k['kra_weight']})
        elif code in new_lines:
            entry = out['kpis'].setdefault(code, {'kinds': [], 'old': old_lines.get(code)})
            entry['kinds'].append(KIND_LABEL[kind])
        elif code in old_lines and kind == 'kpi':
            out['removed_kpis'].append(old_lines[code])
    return out
