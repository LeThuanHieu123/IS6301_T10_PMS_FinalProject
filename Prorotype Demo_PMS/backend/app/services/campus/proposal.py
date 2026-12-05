"""The proposal of a campus (drawer "Đề xuất thay đổi", BR-10.1, BR-10.2) built into a full content on the last bản gốc
version, and checked like the bản gốc: every KRA and KPI more than 0% (BR-02.1, DR-10 of docs v26), two tiers at 100%
(BR-02.3; every KRA checked inside, BR-02.4), rubric range rule (BR-08.2). Nothing is saved here (BR-41.2: no draft).

Form: {kras: [{kra_code, kra_weight, kpis: [{kpi_code, weight_in_kra}]}], rubrics: {kpi_code: [10 levels]}}.
A KPI absent from `rubrics` keeps the rubric of the bản gốc (Reset To Default of the campus, BR-07.2, brief INC-04);
a KPI the campus adds gets the default rubric of the version's rubric chung (DR-47, KPI Number: % × target).
Target, cách đo, chiều tốt, Auto Rating are never in the form (BR-10.2): they come from the bản gốc or the library."""
import copy
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.errors import RuleError
from app.data.library_tables import Kpi, Kra
from app.data.template_tables import CampusTemplate
from app.services.campus import items, state
from app.services.template import rubric, weights
from app.services.template.rubric_edit import parse


def _s(v) -> str | None:
    return None if v is None else str(v)


def _times(v: str | None, kpi: Kpi) -> str | None:
    """A level of the rubric chung (content keeps numbers as text) for this KPI (rubric.times, BR-05.1)."""
    return _s(rubric.times(None if v is None else Decimal(v), kpi.progress_type, kpi.target))


def _library_kpi(kpi: Kpi, chung: list[dict]) -> dict:
    """A KPI of the library the campus adds: attributes of today (frozen in the bản đang dùng), default rubric."""
    levels = [{**lv, 'range_from': _times(lv['range_from'], kpi), 'range_to': _times(lv['range_to'], kpi),
               'is_default_range': 'Y', 'is_default_desc': 'Y'} for lv in chung]
    return {'kpi_code': kpi.kpi_code, 'kpi_name': kpi.kpi_name, 'description': kpi.description, 'kpi_status': kpi.status,
            'unit': kpi.unit, 'progress_type': kpi.progress_type, 'direction': kpi.direction, 'cumulative': kpi.cumulative,
            'target': _s(kpi.target), 'auto_rating': 'Y' if kpi.achievement_input == 'Automation' else 'N',
            'data_source': kpi.data_source, 'rubric_status': 'Default', 'rubric': levels}


def _kpi_entry(db: Session, kra_code: str, code: str, base: dict, cur: dict | None, errors: dict) -> dict | None:
    pair = items.kpis(base).get(code) or (items.kpis(cur).get(code) if cur else None)
    if pair is not None and pair[0]['kra_code'] == kra_code:
        return copy.deepcopy(pair[1])
    kpi = db.get(Kpi, code)
    if kpi is None or kpi.status != 'Active' or kpi.kra_code != kra_code:
        errors[f'kpi.{code}.kpi_code'] = f'{code}: chỉ thêm KPI Active của {kra_code} trong library (BR-10.1)'
        return None
    return _library_kpi(kpi, base['rubric'])


def _kra_entry(db: Session, code: str, base: dict, errors: dict) -> dict | None:
    have = items.kras(base).get(code)
    if have is not None:
        return {k: v for k, v in have.items() if k != 'kpis'}
    kra = db.get(Kra, code)
    if kra is None or kra.status != 'Active':
        errors[f'kra.{code}.kra_code'] = f'{code}: chỉ thêm KRA Active của library (BR-10.1)'
        return None
    return {'kra_code': code, 'kra_name': kra.kra_name, 'kra_status': kra.status, 'sort_order': None}


def _rubric(levels_in: list[dict], entry: dict, errors: dict, code: str) -> None:
    levels = parse(levels_in)
    bad = rubric.range_errors(levels)
    if bad:
        errors.update({f'rubric.{code}.{k}': m for k, m in bad.items()})
        return
    old = weights.levels_of(entry)
    entry['rubric'] = [{'level_code': lv['level_code'], 'enabled': lv['enabled'], 'range_from': _s(lv['range_from']),
                        'range_to': _s(lv['range_to']), 'description': lv['description'],
                        'is_default_range': rubric.flags(lv, o)[0], 'is_default_desc': rubric.flags(lv, o)[1]}
                       for lv, o in zip(levels, old, strict=True)]


def build(db: Session, ct: CampusTemplate, form: dict) -> dict:
    """Content of the proposal; refused (409, every reason under its input) when it breaks BR-10.1, BR-02.3, BR-08.2."""
    base, cur = state.latest(db, ct.template_code), state.current(db, ct)
    errors: dict[str, str] = {}
    out = {**{k: v for k, v in base.items() if k != 'kras'}, 'kras': []}
    seen: set[str] = set()
    for k in form.get('kras') or []:
        entry = _kra_entry(db, k['kra_code'], base, errors)
        if entry is None or k['kra_code'] in {x['kra_code'] for x in out['kras']}:
            continue
        if (e := weights.weight_error(k.get('kra_weight'), 'KRA')):           # DR-10: never 0%
            errors[f'kra.{k["kra_code"]}.kra_weight'] = e
        entry = {**entry, 'kra_weight': _s(k.get('kra_weight')), 'kpis': []}
        for p in k.get('kpis') or []:
            code = p.get('kpi_code')
            if not code or code in seen:
                errors[f'kpi.{code}.kpi_code'] = f'{code} có hai lần trong bản đề xuất'
                continue
            seen.add(code)
            line = _kpi_entry(db, k['kra_code'], code, base, cur, errors)
            if line is None:
                continue
            if (e := weights.weight_error(p.get('weight_in_kra'), 'KPI')):        # DR-10: never 0%
                errors[f'kpi.{code}.weight_in_kra'] = e
            entry['kpis'].append({**line, 'weight_in_kra': _s(p.get('weight_in_kra'))})
        out['kras'].append(entry)
    pairs = items.kpis(out)
    for code, levels in (form.get('rubrics') or {}).items():
        if code not in pairs:
            errors[f'rubric.{code}'] = f'{code} không có trong bản đề xuất'
        else:
            _rubric(levels, pairs[code][1], errors, code)
    if errors:
        raise RuleError(_first_rule(errors), 'Chưa gửi được: ' + '; '.join(dict.fromkeys(errors.values())), errors)
    items.refresh(out)
    problems = weights.weight_problems(out)                              # BR-02.3: what is short (every KRA, BR-02.4)
    if problems:
        raise RuleError('BR-02.3', 'Chưa gửi được: ' + '; '.join(problems), {'kras': '; '.join(problems)})
    return out


def _first_rule(errors: dict[str, str]) -> str:
    if any(k.startswith('rubric.') for k in errors):
        return 'BR-08.2'
    if any(k.endswith(('kra_code', 'kpi_code')) for k in errors):
        return 'BR-10.1'
    return 'BR-02.3'


RESET_PARTS = ('range', 'description', 'both')


def reset_levels(db: Session, ct: CampusTemplate, kpi_code: str, part: str, levels: list[dict]) -> list[dict]:
    """Reset To Default while the Campus HR writes a proposed rubric (BR-07.2, same parts as BR-07.1): back to the bản gốc
    rubric of the KPI on the last version; a KPI the campus adds goes back to the rubric chung of that version (DR-47,
    KPI Number: % × target). part 'both' with no levels = the starting rubric of a KPI. Nothing is saved."""
    if part not in RESET_PARTS:
        raise RuleError('BR-07.2', 'Phần reset là range, description hoặc both')
    base = state.latest(db, ct.template_code)
    pair = items.kpis(base).get(kpi_code)
    if pair is None:
        kpi = db.get(Kpi, kpi_code)
        if kpi is None or kpi.status != 'Active':
            raise RuleError('BR-10.1', f'{kpi_code}: chỉ KPI Active của library (BR-10.1)')
        dft = _library_kpi(kpi, base['rubric'])['rubric']
    else:
        dft = pair[1]['rubric']
    out = []
    mine = {lv['level_code']: lv for lv in levels}
    for d in dft:
        lv = mine.get(d['level_code'])
        take_range = lv is None or part in ('range', 'both')
        take_desc = lv is None or part in ('description', 'both')
        out.append({'level_code': d['level_code'],
                    'enabled': (d['enabled'] == 'Y') if take_range else bool(lv.get('enabled', True)),
                    'range_from': (None if d['range_from'] is None else float(d['range_from'])) if take_range else lv.get('range_from'),
                    'description': d['description'] if take_desc else (lv.get('description') or '')})
    return out
