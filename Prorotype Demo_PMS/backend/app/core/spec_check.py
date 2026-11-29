"""python -m app.core.spec_check  (run by tools/check_drift.py from P3; plan 3.2, design 04 §2).

Checks, for every business table that already has an ORM model:
  - every column of spec/field_map.yaml exists, unless physical_overrides.yaml implements the field differently
    (list_fields as join table / JSONB; computed_fields are computed on read and never stored);
  - every extra column is listed in physical_overrides.yaml (extra_columns, foreign key helpers) or is a surrogate id;
and, for the code: every require("PM-xx", …) refers to an existing permission row; every transition entity used exists.
Exit 1 with a list of problems.
"""
import re
import sys
from pathlib import Path

import yaml

from app.core.config import settings
from app.core.spec import get_spec
from app.data import all_tables  # noqa: F401
from app.data.db import Base

APP = Path(__file__).resolve().parents[1]


def main() -> int:
    spec = get_spec()
    fm = yaml.safe_load((settings.spec_dir / 'field_map.yaml').read_text(encoding='utf-8'))
    ov = yaml.safe_load((settings.spec_dir / 'physical_overrides.yaml').read_text(encoding='utf-8'))
    list_fields = {f['field'] for f in ov['list_fields']} | {f for c in ov.get('computed_fields', []) for f in c['fields']}
    extra = {(e['table'], c) for e in ov['extra_columns'] for c in e.get('columns', [e.get('column')])}
    problems = []
    tables = Base.metadata.tables
    for table, info in fm.items():
        if table not in tables:
            continue                                  # model arrives with its increment
        cols = set(tables[table].columns.keys())
        for col in info['columns']:
            if col not in cols and f'{table}.{col}' not in list_fields:
                problems.append(f'{table}.{col} missing (field_map)')
        for col in cols - set(info['columns']):
            if not ((table, col) in extra or ('*', col) in extra):
                problems.append(f'{table}.{col} not in field_map nor physical_overrides')
    for p in APP.rglob('*.py'):
        text = p.read_text(encoding='utf-8')
        for pm in re.findall(r"require\('(PM-\d\d)'", text) + re.findall(r'check\([^)]*?(PM-\d\d)', text):
            if pm not in spec.permissions:
                problems.append(f'{p.name}: unknown permission {pm}')
        for ent in re.findall(r"transition\(db, '([^']+)'", text):
            if ent not in spec.transitions:
                problems.append(f'{p.name}: unknown status entity {ent}')
    for prob in problems:
        print('SPEC_CHECK', prob)
    print('SPEC_CHECK: ' + ('FAIL' if problems else 'OK'))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
