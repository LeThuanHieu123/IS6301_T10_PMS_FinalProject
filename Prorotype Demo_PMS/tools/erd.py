"""Generate docs/design/ERD.md (Mermaid) from the ORM models (design 04 §1). Usage: python tools/erd.py [--check]"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODE = r'''
import os; os.environ.setdefault("PMS_DB", "test")
from app.data import all_tables  # noqa
from app.data.db import Base
out = ["# ERD (sinh bởi tools/erd.py từ model ORM, không sửa tay)", "", "```mermaid", "erDiagram"]
for t in sorted(Base.metadata.tables.values(), key=lambda t: t.name):
    out.append(f"  {t.name} {{")
    for c in t.columns:
        typ = str(c.type).split("(")[0].replace(" ", "_")
        key = " PK" if c.primary_key else (" FK" if c.foreign_keys else "")
        out.append(f"    {typ} {c.name}{key}")
    out.append("  }")
for t in sorted(Base.metadata.tables.values(), key=lambda t: t.name):
    for fk in sorted(t.foreign_keys, key=lambda f: (f.parent.name, f.column.table.name)):   # stable order (CR-016 gate)
        out.append(f"  {fk.column.table.name} ||--o{{ {t.name} : {fk.parent.name}")
out.append("```")
print("\n".join(out))
'''


def main():
    py = ROOT / 'backend' / '.venv' / 'Scripts' / 'python.exe'
    r = subprocess.run([str(py), '-c', CODE], cwd=ROOT / 'backend', capture_output=True, text=True, encoding='utf-8',
                       env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    if r.returncode != 0:
        raise SystemExit(r.stderr)
    target = ROOT / 'docs' / 'design' / 'ERD.md'
    if '--check' in sys.argv:
        if not target.exists() or target.read_text(encoding='utf-8') != r.stdout:
            print('docs/design/ERD.md out of date: run python tools/erd.py')
            sys.exit(1)
        print('ERD up to date')
        return
    target.write_text(r.stdout, encoding='utf-8')
    print('Wrote docs/design/ERD.md')


if __name__ == '__main__':
    main()
