"""One request as its page shows it (v18, decision 0018 B4, DR-50): the whole template the campus proposes (its
proposal = the content that becomes the bản đang dùng when approved), every item the request changes marked New / Old
(change_lines, against the bản gốc version it was sent on), the rest shown as is.

Marks: a KRA or KPI line gets `change` (kra:… / kpi:…), a KPI gets `rubric_change` (rubric:…, with the old rubric);
items the campus drops are not in the proposal, so they come back as `removed_kpis` of their KRA, or `removed_kras`.
Example REQ-005 (C03, TPL-TCH): KRA-01 shows ACA-05 added (New 30%, Old —) and ACA-01, ACA-02 with their new weights;
every other KRA, KPI and rubric of TPL-TCH is shown unmarked."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import actions
from app.core.context import Actor
from app.data.campus_tables import CampusRequest
from app.data.org_tables import Designation
from app.services.campus import campus_actions, items, state, views
from app.services.template import view


def _lines(db: Session, r: CampusRequest) -> list[dict]:
    base = state.version(db, r.template_code, r.base_version)
    new_kpis, old_kpis = items.kpis(r.proposal), items.kpis(base)
    out = []
    for x in r.change_lines:
        kind, code = x['key'].split(':', 1)
        show = kind == 'rubric' or (kind == 'kpi' and code not in old_kpis and code in new_kpis)
        out.append({**x, 'rubric_new': view.rubric_levels(db, new_kpis[code][1]['rubric']) if show else None,
                    'rubric_old': view.rubric_levels(db, old_kpis[code][1]['rubric']) if show and code in old_kpis else None,
                    'progress_type': new_kpis[code][1]['progress_type'] if show else None,
                    'unit': new_kpis[code][1]['unit'] if show else None})
    return out


def _mark(kras: list[dict], lines: list[dict], base: dict) -> tuple[list[dict], list[dict]]:
    by_key = {x['key']: x for x in lines}
    here = {k['kra_code'] for k in kras}
    base_kpis = items.kpis(base)
    for k in kras:
        k['change'] = by_key.get(f'kra:{k["kra_code"]}')
        codes = {p['kpi_code'] for p in k['kpis']}
        for p in k['kpis']:
            p['change'] = by_key.get(f'kpi:{p["kpi_code"]}')
            p['rubric_change'] = by_key.get(f'rubric:{p["kpi_code"]}')
        k['removed_kpis'] = [x for key, x in by_key.items() if key.startswith('kpi:') and key[4:] not in codes
                             and key[4:] in base_kpis and base_kpis[key[4:]][0]['kra_code'] == k['kra_code']]
    removed = [x for key, x in by_key.items() if key.startswith('kra:') and key[4:] not in here]
    return kras, removed


def request_detail(db: Session, actor: Actor, r: CampusRequest, sees_all: bool) -> dict:
    base = state.version(db, r.template_code, r.base_version)
    lines = _lines(db, r)
    c = r.proposal
    kras, removed = _mark(view.kras(db, actor, c, False), lines, base)
    names = {d.designation_code: d.name_en for d in db.scalars(select(Designation))}
    rel = campus_actions.relations(db, actor, r.org_code)
    return {**views.request_row(db, actor, r), 'note': r.note, 'status_before': r.status_before, 'lines': lines,
            'template_open': views.opens_template(db, sees_all, r.template_code, r.org_code),
            'template': {'template_name': c.get('template_name') or r.template_code, 'description': c.get('description'),
                         'designation_list': [{'code': x, 'name': names.get(x, x)} for x in c.get('designation_codes') or []],
                         'applicable_campus_codes': (base or {}).get('applicable_campus_codes') or [],
                         'kras': kras, 'removed_kras': removed, 'rubric_chung': view.rubric_chung(db, c, False), **view.totals(c)},
            'blocked': actions.blocked_reasons(db, actor, campus_actions.REQUEST_ALL, r, rel),
            'resubmit': None}                # v19: approving changes no goal sheet; the Apply after it does (decision 0022 B2)
