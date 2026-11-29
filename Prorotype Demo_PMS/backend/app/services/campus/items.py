"""Items of a template content (services/template/content.py) that a campus may hold differently from the bản gốc
(BR-40.1, docx 5.2 A) and how two contents differ item by item. One key per item:

    kra:KRA-01     the KRA is there or not, and its weight
    kpi:ACA-01     the KPI is there or not (under its KRA), and its weight in the KRA
    rubric:ACA-01  the rubric of a KPI that both contents have
    attr:ACA-01    attributes of a KPI (target, unit, cách đo, chiều tốt, cộng dồn, Auto Rating): the campus only follows
                   them (BR-10.2, BR-40.3), so they are never a campus part

`take` copies one item from a source content into a target content; the bản campus is always "a bản gốc version with
some items taken from elsewhere" (the bản đang dùng, the proposal of the campus)."""
import copy

from app.services.template.diff import ATTRS
from app.services.template.weights import dec, effective, pct

CAMPUS_KINDS = ('kra', 'kpi', 'rubric')          # what a campus part can be (BR-40.1)
ORDER = {'kra': 0, 'kpi': 1, 'rubric': 2, 'attr': 3}


def kras(c: dict) -> dict[str, dict]:
    return {k['kra_code']: k for k in c['kras']}


def kpis(c: dict) -> dict[str, tuple[dict, dict]]:
    return {p['kpi_code']: (k, p) for k in c['kras'] for p in k['kpis']}


def _n(v):
    return None if v is None else dec(v)


def same_rubric(a: list[dict], b: list[dict]) -> bool:
    return all(x['level_code'] == y['level_code'] and x['enabled'] == y['enabled'] and _n(x['range_from']) == _n(y['range_from'])
               and (x['description'] or '').strip() == (y['description'] or '').strip() for x, y in zip(a, b, strict=True))


def _attrs(p: dict) -> dict:
    return {f: (_n(p[f]) if f == 'target' else p[f]) for f in ATTRS}


def diff(a: dict, b: dict) -> list[str]:
    """Keys of the items where content b differs from content a, KRA first, then KPI, rubric, attributes."""
    out = []
    ka, kb = kras(a), kras(b)
    for code in [*ka, *(c for c in kb if c not in ka)]:
        x, y = ka.get(code), kb.get(code)
        if (x is None) != (y is None) or (x and y and dec(x['kra_weight']) != dec(y['kra_weight'])):
            out.append(f'kra:{code}')
    pa, pb = kpis(a), kpis(b)
    for code in [*pa, *(c for c in pb if c not in pa)]:
        x, y = pa.get(code), pb.get(code)
        if (x is None) != (y is None) or x[0]['kra_code'] != y[0]['kra_code'] or dec(x[1]['weight_in_kra']) != dec(y[1]['weight_in_kra']):
            out.append(f'kpi:{code}')
        if x and y and not same_rubric(x[1]['rubric'], y[1]['rubric']):
            out.append(f'rubric:{code}')
        if x and y and _attrs(x[1]) != _attrs(y[1]):
            out.append(f'attr:{code}')
    return sorted(out, key=lambda k: ORDER[k.split(':')[0]])


def campus_part(keys: list[str]) -> list[str]:
    return [k for k in keys if k.split(':')[0] in CAMPUS_KINDS]


def same_item(a: dict, b: dict, key: str) -> bool:
    """Do contents a and b hold item `key` the same way?"""
    return key not in diff(a, b)


def take(target: dict, source: dict, key: str) -> None:
    """Make item `key` of target what it is in source (target is changed in place)."""
    kind, code = key.split(':', 1)
    if kind == 'kra':
        src, at = kras(source).get(code), next((i for i, k in enumerate(target['kras']) if k['kra_code'] == code), None)
        if src is None and at is not None:
            del target['kras'][at]
        elif src is not None and at is None:
            target['kras'].append(copy.deepcopy(src))
        elif src is not None:
            target['kras'][at]['kra_weight'] = src['kra_weight']
    elif kind == 'kpi':
        src, have = kpis(source).get(code), kpis(target).get(code)
        if src is None:
            if have:
                have[0]['kpis'] = [p for p in have[0]['kpis'] if p['kpi_code'] != code]
        elif have:
            have[1]['weight_in_kra'] = src[1]['weight_in_kra']
        else:
            parent = kras(target).get(src[0]['kra_code'])
            if parent is None:
                parent = {**copy.deepcopy({k: v for k, v in src[0].items() if k != 'kpis'}), 'kpis': []}
                target['kras'].append(parent)
            parent['kpis'].append(copy.deepcopy(src[1]))
    elif kind == 'rubric':
        src, have = kpis(source).get(code), kpis(target).get(code)
        if src and have:
            have[1]['rubric'] = copy.deepcopy(src[1]['rubric'])
            have[1]['rubric_status'] = src[1]['rubric_status']
            if 'campus_rubric' in src[1]:
                have[1]['campus_rubric'] = src[1]['campus_rubric']
    refresh(target)


def refresh(c: dict) -> None:
    """Effective weight of every KPI line again (BR-03.2) after weights moved."""
    for k in c['kras']:
        for p in k['kpis']:
            p['effective_weight'] = str(effective(k['kra_weight'], p['weight_in_kra']))


def _rubric_text(levels: list[dict], other: list[dict], new: bool) -> str:
    """The levels of `levels` that differ from `other`: '1A từ 4.6; 3A đúng 4; description 1A, 1B; tắt 2B'. The old side
    (bản gốc) shows only its ranges; the new side also says which descriptions changed and which levels are off."""
    rng, desc, off = [], [], []
    for x, y in zip(levels, other, strict=True):
        if x['enabled'] != y['enabled'] and x['enabled'] != 'Y':
            off.append(x['level_code'])
        elif _n(x['range_from']) != _n(y['range_from']) or (x['enabled'] != y['enabled']):
            frm = _n(x['range_from'])
            exact = frm is not None and _n(x.get('range_to')) == frm
            rng.append(f'{x["level_code"]} {"đúng" if exact else "từ"} {pct(frm) if frm is not None else "—"}')
        if (x['description'] or '').strip() != (y['description'] or '').strip():
            desc.append(x['level_code'])
    if not new:
        return '; '.join(rng) or 'Range như nhau, description khác'
    said = 'cả 10 mức' if len(desc) == len(levels) else ', '.join(desc)
    parts = rng + ([f'description {said}'] if desc else []) + ([f'tắt {", ".join(off)}'] if off else [])
    return '; '.join(parts) or 'như nhau'


def label(c: dict, other: dict, key: str) -> str:
    kind, code = key.split(':', 1)
    if kind == 'kra':
        k = kras(c).get(code) or kras(other).get(code)
        return f'KRA {code} {k["kra_name"]}'
    p = (kpis(c).get(code) or kpis(other).get(code))[1]
    return {'kpi': f'KPI {code} {p["kpi_name"]}', 'rubric': f'Rubric {code}', 'attr': f'Thuộc tính {code}'}[kind]


def value(c: dict, other: dict, key: str, new: bool = True) -> str | None:
    """How content c holds item `key`, in words, next to `other` (the other side of a New / Old line); new=False for the
    Old side (bản gốc, or the value in force). None when c does not have the item (shown "—", decision 0018 B6)."""
    kind, code = key.split(':', 1)
    if kind == 'kra':
        k = kras(c).get(code)
        return f'{pct(k["kra_weight"])}%' if k else None
    pair = kpis(c).get(code)
    if pair is None:
        return None
    k, p = pair
    if kind == 'kpi':
        return f'{pct(p["weight_in_kra"])}% trong {k["kra_code"]}'
    o = kpis(other).get(code)
    if kind == 'rubric':
        return _rubric_text(p['rubric'], o[1]['rubric'], new) if o else 'Rubric mặc định'
    mine, theirs = _attrs(p), (_attrs(o[1]) if o else {})
    return '; '.join(f'{name} {pct(mine[f]) if f == "target" else mine[f]}' for f, name in ATTRS.items() if mine[f] != theirs.get(f))
