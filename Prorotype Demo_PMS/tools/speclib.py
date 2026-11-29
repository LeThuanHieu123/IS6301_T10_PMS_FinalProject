"""Single place that enumerates spec items (plan 3.2, 3.3). Used by check_drift, rtm and gen_briefs.

Item ids:
  BR-xx.y   business rule part          (spec/business_rules.yaml)
  TS-xx.y   test scenario step          (spec/test_scenarios.yaml)
  DR-xx     docx-only rule              (spec/docx_rules.yaml)
  PM-nn     permission row              (spec/permissions.yaml rows, explicit stable `id`)
  VIS-n     docx Bảng 3 row             (spec/permissions.yaml visibility, explicit stable `id`)
  TR-<entity>.<event>><to>              status transition (spec/statuses.yaml)
  MN-x.y    menu / sub-menu visible per role (spec/menu_access.yaml)
An item owned by one increment and also tested in another has a second item "<id>@INC-x".
Tests mark coverage with pytest markers: br(...), ts(...) or req(...) (any id).
"""
import hashlib
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / 'spec'
OWNERS = {'P3', 'P5'} | {f'INC-{i}' for i in range(1, 10)}


def load(name):
    return yaml.safe_load((SPEC / name).read_text(encoding='utf-8'))


def slug(s):
    return re.sub(r'[^0-9A-Za-z]+', '_', str(s)).strip('_').lower()


def hash_obj(o):
    return hashlib.sha256(json.dumps(o, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:16]


def items():
    """Yield dicts: id, owner, kind, text."""
    out = []
    for v in load('business_rules.yaml').values():
        for p in v['parts']:
            out.append({'id': p['id'], 'owner': p['owner'], 'kind': 'BR', 'text': p['rule'], 'note': p.get('note')})
            for o in p.get('also', []):
                out.append({'id': f'{p["id"]}@{o}', 'owner': o, 'kind': 'BR', 'text': p['rule'], 'note': p.get('note')})
    for v in load('test_scenarios.yaml').values():
        for s in v['steps']:
            out.append({'id': s['id'], 'owner': s['owner'], 'kind': 'TS', 'text': f'{s["do"]} → {s["expect"]}', 'note': s.get('note'), 'given': s.get('given')})
    for r in load('docx_rules.yaml')['rules']:
        out.append({'id': r['id'], 'owner': r['owner'], 'kind': 'DR', 'text': r['rule'], 'note': r.get('note')})
        for o in r.get('also', []):
            out.append({'id': f'{r["id"]}@{o}', 'owner': o, 'kind': 'DR', 'text': r['rule'], 'note': r.get('note')})
    pm = load('permissions.yaml')
    for r in pm['rows']:
        txt = r['key'] + ' | ' + ', '.join(f'{k}: {r[k]}' for k in ('CHR', 'CAHR', 'L1', 'EMP', 'SYS') if r.get(k))
        out.append({'id': r['id'], 'owner': r['owner'], 'kind': 'PM', 'text': txt, 'note': r.get('note')})
        for o in r.get('also', []):
            out.append({'id': f'{r["id"]}@{o}', 'owner': o, 'kind': 'PM', 'text': txt, 'note': r.get('note')})
    for r in pm['visibility']['rows']:
        txt = r['data'] + ' | ' + ', '.join(f'{k}: {r[k]}' for k in ('CHR', 'CAHR', 'L1', 'EMP'))
        out.append({'id': r['id'], 'owner': r['owner'], 'kind': 'VIS', 'text': txt, 'note': r.get('note')})
    for m in load('menu_access.yaml')['menus']:
        txt = f'{m["sub"]} | ' + ', '.join(f'{k}: {m[k]}' for k in ('CHR', 'CAHR', 'L1', 'EMP'))
        out.append({'id': m['id'], 'owner': 'P3', 'kind': 'MN', 'text': txt, 'note': m.get('note')})
    # Dashboard (decision 0009 A10): the Overview of each actor and the 10 report pages, from xlsx Menu_Structure (menu.yaml)
    menu = load('menu.yaml')
    actor = {'Corporate HR': 'CHR', 'Campus HR': 'CAHR', 'L1 Manager': 'L1', 'Employee': 'EMP'}
    for o in menu['overview']:
        txt = f'Overview của {o["actor"]}: thẻ: {o["cards"]} | việc cần làm: {o["todo"]} | biểu đồ: {o["charts"]} | mở: {o["opens"]}'
        out.append({'id': f'OV-{actor[o["actor"]]}', 'owner': 'INC-9', 'kind': 'DB', 'text': txt, 'note': None})
    for d in menu['dashboards']:
        txt = f'{d["page"]} {d["name"]}: {d["content"]} | ' + ', '.join(f'{k}: {d[k] or "-"}' for k in ('CHR', 'CAHR', 'L1', 'EMP'))
        out.append({'id': d['page'], 'owner': 'INC-9', 'kind': 'DB', 'text': txt, 'note': None})
    seen = set()
    for ent, v in load('statuses.yaml').items():
        for t in v.get('transitions', []):
            frm = t['from'] if isinstance(t['from'], str) else '/'.join(t['from'])
            tid = f'TR-{slug(ent)}.{t["event"]}>{slug(t["to"]) or "x"}'
            if tid in seen:
                tid = f'{tid}<{slug(frm)}'
            seen.add(tid)
            out.append({'id': tid, 'owner': t['owner'], 'kind': 'TR', 'text': f'{ent}: {frm} → {t["to"]} ({t["event"]}, {t["actor"]})', 'note': t.get('note')})
    return out
