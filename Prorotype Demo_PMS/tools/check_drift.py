"""Drift check between the source docs and the spec (plan 3.2). Exit 1 on any error.

Usage:
  python tools/check_drift.py                         check
  python tools/check_drift.py --list-changed          print the refs that need review (no stamp)
  python tools/check_drift.py --stamp REF... --reason "…"   after reviewing, record the current hashes of these refs
                                                      (REF = exact key or prefix, e.g. "row::Business_Rules::BR-35" or "sheet::")
  python tools/check_drift.py --stamp-all --reason "…"      only allowed when spec/stamps.json does not exist yet (first G1)
Every stamp is appended to spec/stamp_log.md (date, refs, reason).

What is tracked (G1 finding 13):
  row::<sheet>::<key>      xlsx rows behind hand-normalized YAML (BR, TS, Status_Catalog, Role_Permission) + the YAML entry hash
  sheet::<name>            every other xlsx sheet as a whole (generated specs, seed and golden data)
  docx_section::<heading>  every docx section;  docx_table::<n>  every docx table
  yaml::<file>::<entry>    hand-normalized entries without a row source (docx_rules, visibility) — YAML entry hash
A ref fails when it was never stamped, when its source hash changed, or when its YAML entry changed since the stamp.
Also: coverage (every BR / TS / status / permission row normalized), unique ids, valid owners, valid references,
generated files up to date (gen_structured, gen_briefs), and, from P3, code against spec (backend/app/core/spec_check.py).
"""
import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from speclib import OWNERS, ROOT, SPEC, hash_obj, items, load

RAW = SPEC / 'raw'
STAMPS = SPEC / 'stamps.json'
STAMP_LOG = SPEC / 'stamp_log.md'
ROW_SHEETS = ('Business_Rules', 'Test_Scenarios', 'Status_Catalog', 'Role_Permission')

errors, warnings = [], []


def raw_rows(sheet):
    return {r['key']: r for r in json.loads((RAW / f'xlsx_{sheet}.json').read_text(encoding='utf-8'))}


def file_sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def check_lock():
    lock = json.loads((SPEC / 'SOURCE.lock').read_text(encoding='utf-8'))
    for k in ('docx', 'xlsx'):
        if file_sha(ROOT.parent / lock[k]['path']) != lock[k]['sha256']:   # path relative to the repo root (absolute still works)
            errors.append(f'{k} changed since extraction: run python tools/extract_raw.py, then review drift')
    return lock


def check_generated():
    for tool in (['gen_structured.py', '--check'], ['gen_briefs.py', '--check']):
        r = subprocess.run([sys.executable, str(ROOT / 'tools' / tool[0]), tool[1]], capture_output=True, text=True)
        if r.returncode != 0:
            errors.append(r.stdout.strip() + f': run python tools/{tool[0]}')


def build_refs(lock):
    """Return {ref: {'src': hash or None, 'yaml': hash or None}} and run coverage checks."""
    refs = {}
    br, ts, st, pm, dr = load('business_rules.yaml'), load('test_scenarios.yaml'), load('statuses.yaml'), load('permissions.yaml'), load('docx_rules.yaml')
    sections = json.loads((RAW / 'docx_sections.json').read_text(encoding='utf-8'))
    tables = json.loads((RAW / 'docx_tables.json').read_text(encoding='utf-8'))

    def row_ref(sheet, key, yaml_obj, entry):
        rows = raw_rows(sheet)
        if key not in rows:
            errors.append(f'{sheet} row "{key}" referenced by spec does not exist')
            return
        ref = f'row::{sheet}::{key}#{entry}'          # one ref per (source row, spec entry): no overwrite (G1 R9)
        if ref in refs:
            errors.append(f'duplicate ref {ref}')
        refs[ref] = {'src': rows[key]['hash'], 'yaml': hash_obj(yaml_obj)}

    # coverage + row refs
    for sheet, data, prefix in (('Business_Rules', br, 'BR-'), ('Test_Scenarios', ts, 'TS-')):
        raw_ids = {k for k in raw_rows(sheet) if k.startswith(prefix)}
        for k in sorted(raw_ids - set(data)):
            errors.append(f'{k} in xlsx has no entry in spec')
        for k in sorted(set(data) - raw_ids):
            errors.append(f'{k} in spec is not in xlsx')
        for k, v in data.items():
            if not v.get('parts' if prefix == 'BR-' else 'steps'):
                errors.append(f'{k} has no {"parts" if prefix == "BR-" else "steps"}')
            row_ref(sheet, v['source']['key'], v, k)
    raw_st = {k for k, r in raw_rows('Status_Catalog').items() if r['row'] >= 5}
    yaml_st = set()
    for ent, v in st.items():
        for k in v['source_keys']:
            yaml_st.add(k)
            row_ref('Status_Catalog', k, v, f'statuses.yaml:{ent}')
    for k in sorted(raw_st ^ yaml_st):
        errors.append(f'Status_Catalog key mismatch: "{k}"')
    raw_pm = {k for k, r in raw_rows('Role_Permission').items() if r['row'] >= 5}
    pm_ids = [row.get('id') for row in pm['rows']] + [row.get('id') for row in pm['visibility']['rows']]
    if None in pm_ids or len(set(pm_ids)) != len(pm_ids):
        errors.append('permissions.yaml: every row and visibility row needs a unique stable id (PM-nn / VIS-n)')
    for row in pm['rows']:
        row_ref('Role_Permission', row['key'], row, row.get('id'))
    for k in sorted(raw_pm ^ {row['key'] for row in pm['rows']}):
        errors.append(f'Role_Permission key mismatch: "{k}"')
    refs['yaml::permissions.yaml::visibility'] = {'src': None, 'yaml': hash_obj(pm['visibility'])}
    refs['yaml::docx_rules.yaml::section8'] = {'src': None, 'yaml': hash_obj(dr['section8'])}
    ms = json.loads((RAW / 'xlsx_Menu_Structure.json').read_text(encoding='utf-8'))
    dd_rows = json.loads((RAW / 'xlsx_Data_Dictionary.json').read_text(encoding='utf-8'))
    refs['yaml::physical_overrides.yaml'] = {'src': hash_obj([r['hash'] for r in dd_rows]), 'yaml': hash_obj(load('physical_overrides.yaml'))}   # G2 R8, N1
    refs['yaml::menu_access.yaml'] = {'src': hash_obj([r['hash'] for r in ms]), 'yaml': hash_obj(load('menu_access.yaml'))}   # G2 #17
    for r in dr['rules']:
        refs[f'yaml::docx_rules.yaml::{r["id"]}'] = {'src': None, 'yaml': hash_obj(r)}
        src = r['source']
        if 'sheet' in src:
            row_ref(src['sheet'], src['key'], r, f'docx_rules.yaml:{r["id"]}')
        else:
            hits = [s for s in sections if s['heading'].startswith(src['docx_section']) and any(src['contains'] in t for t in s['text'])]
            hit_tables = [t for t in tables if any(src['contains'] in x for x in t['rows'])]
            if not hits and not hit_tables:
                errors.append(f'{r["id"]}: text "{src["contains"]}" not found in docx section {src["docx_section"]}')
    for needle in (pm['visibility']['source']['docx_table_contains'], dr['section8']['source']['docx_table_contains']):
        if len([t for t in tables if any(needle in x for x in t['rows'])]) != 1:
            errors.append(f'docx table "{needle}" not found exactly once')

    # whole-sheet and whole-docx refs (everything else)
    for p in sorted(RAW.glob('xlsx_*.json')):
        name = p.stem[5:]
        if name not in ROW_SHEETS:
            rows = json.loads(p.read_text(encoding='utf-8'))
            refs[f'sheet::{name}'] = {'src': hash_obj([r['hash'] for r in rows]), 'yaml': None}
    for s in sections:
        refs[f'docx_section::{s["heading"]}'] = {'src': s['hash'], 'yaml': None}
    for t in tables:
        refs[f'docx_table::{t["table"]:02d}'] = {'src': t['hash'], 'yaml': None}

    # ids, owners, references
    all_items = items()
    ids = [i['id'] for i in all_items]
    for d in sorted({x for x in ids if ids.count(x) > 1}):
        errors.append(f'duplicate item id {d}')
    for i in all_items:
        if i['owner'] not in OWNERS:
            errors.append(f'{i["id"]}: owner {i["owner"]} invalid')
    part_ids = {i['id'] for i in all_items if i['kind'] in ('BR', 'DR')}
    for ent, v in st.items():
        states = set(v['states'])
        for t in v.get('transitions', []):
            for b in t.get('br', []):
                if b not in part_ids:
                    errors.append(f'statuses.yaml {ent}: unknown BR part {b}')
            for end in ([t['from']] if isinstance(t['from'], str) else t['from']) + [t['to']]:
                if end not in states and end not in ('-',) and not end.startswith('('):
                    errors.append(f'statuses.yaml {ent}: unknown state {end}')
    for row_no, m in dr['section8']['rows'].items():
        for target in m.get('maps_to', []):
            if not target.endswith('.yaml') and target not in part_ids:
                errors.append(f'docx_rules section8 row {row_no}: unknown target {target}')
    s8 = next(t for t in tables if any(dr['section8']['source']['docx_table_contains'] in x for x in t['rows']))
    s8_rows = {r.split(' | ')[0] for r in s8['rows'][1:]}
    for k in sorted(s8_rows ^ set(dr['section8']['rows'])):
        errors.append(f'docx mục 8 row "{k}" not mapped (or mapped but missing)')
    for inc in sorted(OWNERS - {'P5'}):
        if inc not in {i['owner'] for i in all_items if i['kind'] == 'BR'}:
            warnings.append(f'{inc} owns no BR part')
    return refs


def check_code():
    gen = ROOT / 'backend' / 'app' / 'core' / 'spec_check.py'
    if gen.exists():
        py = ROOT / 'backend' / '.venv' / 'Scripts' / 'python.exe'
        r = subprocess.run([str(py), '-m', 'app.core.spec_check'], capture_output=True, text=True, cwd=ROOT / 'backend')
        if r.returncode != 0:
            errors.append('code differs from spec: ' + (r.stdout + r.stderr).strip()[-600:])


def write_stamps(stamps, keys, refs, reason):
    for k in keys:
        stamps[k] = refs[k]
    STAMPS.write_text(json.dumps(dict(sorted(stamps.items())), ensure_ascii=False, indent=1), encoding='utf-8')
    with open(STAMP_LOG, 'a', encoding='utf-8') as f:
        if f.tell() == 0:
            f.write('# Stamp log (tools/check_drift.py)\n\n| Thời điểm | Số ref | Ref | Lý do |\n|---|---|---|---|\n')
        shown = ', '.join(keys[:6]) + (f' … (+{len(keys) - 6})' if len(keys) > 6 else '')
        f.write(f'| {dt.datetime.now().isoformat(timespec="seconds")} | {len(keys)} | {shown} | {reason} |\n')
    print(f'Stamped {len(keys)} ref(s); logged in spec/stamp_log.md')


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    args = sys.argv[1:]
    lock = check_lock()
    check_generated()
    refs = build_refs(lock)
    stamps = json.loads(STAMPS.read_text(encoding='utf-8')) if STAMPS.exists() else {}
    pending = []
    for k, cur in sorted(refs.items()):
        old = stamps.get(k)
        if old is None:
            pending.append((k, 'never reviewed'))
        elif old['src'] != cur['src']:
            pending.append((k, 'source changed since review'))
        elif old['yaml'] != cur['yaml']:
            pending.append((k, 'YAML entry changed since review'))
    for k in sorted(set(stamps) - set(refs)):
        warnings.append(f'stamp without ref (source or entry removed): {k}')

    if '--stamp' in args or '--stamp-all' in args:
        if errors:
            print('Not stamped, fix errors first:')
            for e in errors:
                print('  ERROR', e)
            sys.exit(1)
        if '--reason' not in args:
            sys.exit('--reason "…" is required')
        reason = args[args.index('--reason') + 1]
        if '--stamp-all' in args:
            if STAMPS.exists():
                sys.exit('--stamp-all is only for the first stamp; stamp refs explicitly')
            write_stamps(stamps, sorted(refs), refs, reason)
            return
        sel = args[args.index('--stamp') + 1: args.index('--reason') if args.index('--reason') > args.index('--stamp') else None]
        keys = sorted({k for k, _ in pending for pre in sel if k == pre or k.startswith(pre)})
        if not keys:
            sys.exit('No pending ref matches ' + ', '.join(sel))
        write_stamps(stamps, keys, refs, reason)
        return
    if '--list-changed' in args:
        for k, why in pending:
            print(f'{why:32} {k}')
        print(f'{len(pending)} ref(s) need review')
        return
    for k, why in pending:
        errors.append(f'{why}: {k}')
    check_code()
    for w in warnings:
        print('WARN ', w)
    for e in errors[:60]:
        print('ERROR', e)
    if len(errors) > 60:
        print(f'... and {len(errors) - 60} more errors')
    print(f'DRIFT: {"FAIL" if errors else "OK"} ({len(refs)} refs checked, {len(pending)} pending review)')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
