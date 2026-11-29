"""What changed between two contents of a template (content.py): one item per changed thing, Old / New, for the
History tab (one published version against the one before). Items: name, designations, KRA added / removed / weight,
KPI added / removed / weight / attribute (target, unit, cách đo, chiều tốt, cộng dồn, Auto Rating), rubric chung of the
template (CR-011), rubric of a KPI.
INC-4 uses the same items for the change icons of a new version (BR-40.3)."""
from app.core import rich_text
from app.services.template.weights import pct

ATTRS = {'target': 'target', 'unit': 'đơn vị', 'progress_type': 'cách đo', 'direction': 'chiều tốt',
         'cumulative': 'cộng dồn trong năm', 'auto_rating': 'Auto Rating'}


def _item(item: str, old, new) -> dict:
    return {'item': item, 'old': old, 'new': new}


def _num(v) -> str | None:
    return None if v is None else pct(v)


def _rubric(old: list[dict], new: list[dict]) -> str | None:
    rng = [n['level_code'] for o, n in zip(old, new, strict=True) if _num(o['range_from']) != _num(n['range_from'])]
    desc = [n['level_code'] for o, n in zip(old, new, strict=True) if o['description'] != n['description']]
    off = [n['level_code'] for o, n in zip(old, new, strict=True) if o['enabled'] == 'Y' and n['enabled'] != 'Y']
    on = [n['level_code'] for o, n in zip(old, new, strict=True) if o['enabled'] != 'Y' and n['enabled'] == 'Y']
    parts = [f'{label} {", ".join(x)}' for label, x in (('range', rng), ('description', desc), ('tắt', off), ('bật', on)) if x]
    return '; '.join(parts) or None


def changes(old: dict | None, new: dict) -> list[dict]:
    if old is None:
        return []
    out = []
    if old['template_name'] != new['template_name']:
        out.append(_item('Tên template', old['template_name'], new['template_name']))
    if old.get('description') != new.get('description'):                  # CR-014: versions before it have none
        out.append(_item('Mô tả', rich_text.plain(old.get('description')) or '—', rich_text.plain(new.get('description')) or '—'))
    if old['designation_codes'] != new['designation_codes']:
        out.append(_item('Chức danh áp dụng', ', '.join(old['designation_codes']), ', '.join(new['designation_codes'])))
    a, b = old.get('applicable_campus_codes'), new.get('applicable_campus_codes')
    if a is not None and b is not None and a != b:                               # v18, BR-38.9
        out.append(_item('Cơ sở áp dụng', ', '.join(old['applicable_campus_codes']) or '—', ', '.join(new['applicable_campus_codes']) or '—'))
    if old.get('rubric') and new.get('rubric') and (summary := _rubric(old['rubric'], new['rubric'])) is not None:
        out.append(_item('Rubric chung', None, summary))
    o_kra = {k['kra_code']: k for k in old['kras']}
    n_kra = {k['kra_code']: k for k in new['kras']}
    for code in [c for c in o_kra if c not in n_kra]:
        out.append(_item(f'KRA {code}', f'{_num(o_kra[code]["kra_weight"])}%', 'bỏ'))
    for code, k in n_kra.items():
        if code not in o_kra:
            out.append(_item(f'KRA {code}', 'chưa có', f'thêm, {_num(k["kra_weight"])}%'))
        elif _num(o_kra[code]['kra_weight']) != _num(k['kra_weight']):
            out.append(_item(f'Trọng số {code}', f'{_num(o_kra[code]["kra_weight"])}%', f'{_num(k["kra_weight"])}%'))
    o_kpi = {p['kpi_code']: p for k in old['kras'] for p in k['kpis']}
    n_kpi = {p['kpi_code']: p for k in new['kras'] for p in k['kpis']}
    for code in [c for c in o_kpi if c not in n_kpi]:
        out.append(_item(f'KPI {code}', f'{_num(o_kpi[code]["weight_in_kra"])}%', 'bỏ'))
    for code, p in n_kpi.items():
        o = o_kpi.get(code)
        if o is None:
            out.append(_item(f'KPI {code}', 'chưa có', f'thêm, {_num(p["weight_in_kra"])}%'))
            continue
        if _num(o['weight_in_kra']) != _num(p['weight_in_kra']):
            out.append(_item(f'Trọng số {code}', f'{_num(o["weight_in_kra"])}%', f'{_num(p["weight_in_kra"])}%'))
        for f, label in ATTRS.items():
            a, b = (_num(o[f]), _num(p[f])) if f == 'target' else (o[f], p[f])
            if a != b:
                out.append(_item(f'{code} · {label}', a, b))
        if (summary := _rubric(o['rubric'], p['rubric'])) is not None:
            out.append(_item(f'Rubric {code}', None, summary))
    return out
