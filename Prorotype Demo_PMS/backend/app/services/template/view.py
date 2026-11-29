"""Template content (content.py) as the API shows it: numbers as numbers, totals of the two tiers (DR-03), rubrics with
the range each level really covers after Enable Rating off (BR-09.1), and the label / points of the fixed scale."""
from sqlalchemy.orm import Session

from app.core import actions
from app.core.context import Actor
from app.data.library_tables import Kpi
from app.services.library import library_actions
from app.services.template import weights
from app.services.template.rubric import effective, scale


def num(v):
    return None if v is None else float(v)


def _rubric(levels: list[dict], meta: dict) -> list[dict]:
    eff = effective(weights.levels_of({'rubric': levels}))
    out = []
    for lv, e in zip(levels, eff, strict=True):
        s = meta[lv['level_code']]
        out.append({**lv, 'range_from': num(lv['range_from']), 'range_to': num(lv['range_to']), 'points': s.points,
                    'label': s.label, 'merged_into': e['merged_into'], 'absorbs': e['absorbs'], 'eff_from': num(e['eff_from']),
                    'eff_to': num(e['eff_to']), 'eff_from_exclusive': e['eff_from_exclusive'], 'eff_to_inclusive': e['eff_to_inclusive']})
    return out


def rubric_levels(db: Session, levels: list[dict]) -> list[dict]:
    """One rubric of a content as the API shows it (used by the lines of a campus request, INC-4)."""
    return _rubric(levels, {s.level_code: s for s in scale(db)})


def kras(db: Session, actor: Actor, content: dict, can_rubric: bool) -> list[dict]:
    meta = {s.level_code: s for s in scale(db)}
    out = []
    for k in content['kras']:
        rows = []
        for p in k['kpis']:
            kpi = db.get(Kpi, p['kpi_code'])
            rows.append({**p, 'target': num(p['target']), 'weight_in_kra': num(p['weight_in_kra']),
                         'effective_weight': num(p['effective_weight']), 'rubric': _rubric(p['rubric'], meta),
                         'rubric_actions': (['edit'] + (['reset'] if p['rubric_status'] == 'Customized' else [])) if can_rubric else [],
                         'kpi_actions': actions.allowed_actions(db, actor, [library_actions.ACTIVATE], kpi, set())})
        out.append({'kra_code': k['kra_code'], 'kra_name': k['kra_name'], 'kra_weight': num(k['kra_weight']),
                    'sort_order': k['sort_order'], 'kpi_total': num(weights.kpi_total(k)), 'kpis': rows})
    return out


def rubric_chung(db: Session, content: dict, can_rubric: bool) -> dict | None:
    """Rubric chung of the template (CR-011), in %: shown above the KPI rubrics; KPI lines still Default follow it."""
    if not content.get('rubric'):
        return None
    meta = {s.level_code: s for s in scale(db)}
    st = content['rubric_status']
    return {'rubric_status': st, 'rubric': _rubric(content['rubric'], meta),
            'rubric_actions': (['edit'] + (['reset'] if st == 'Customized' else [])) if can_rubric else []}


def totals(content: dict) -> dict:
    return {'kra_total': num(weights.kra_total(content)),
            'effective_total': num(sum((weights.dec(p['effective_weight']) for k in content['kras'] for p in k['kpis']),
                                       weights.dec(0))),
            'weight_problems': weights.weight_problems(content),
            'publish_problems': [m for _, m in weights.publish_problems(content)]}
