"""Run every automatic check before closing a task, CR or gate (plan 8, 10). Exit 1 if any check fails. Writes no file
(run python tools/rtm.py to refresh docs/RTM.md before; the rtm step only checks it).

Usage: python scripts/check_all.py [--gate INC-x]
  1. doctor            environment
  2. drift             spec vs source docs (tools/check_drift.py)
  3. briefs            module briefs up to date (tools/gen_briefs.py --check)
  4. backend tests     pytest on pms_test (when backend/tests exists)
  5. frontend          type check (when frontend/node_modules exists)
  6. rtm               traceability; with --gate INC-x every part / step owned by INC-x must have a test
  0. file size         no hand-written code file over 300 lines (generated files and shadcn/ui excluded)
  7. changelog        files changed since the latest snapshot under backend/app or frontend/src must be named
                       in a CHANGELOG.md line added since that snapshot
"""
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PY = sys.executable
VENV_PY = ROOT / 'backend' / '.venv' / 'Scripts' / 'python.exe'
NODE_DIR = Path(os.environ.get('PMS_DEVTOOLS', r'D:\DevTools')) / 'node'
sys.path.insert(0, str(ROOT / 'tools'))
from snaplib import latest_snapshot, manifest_of_dir, manifest_of_zip, read_from  # noqa: E402

results = []


def step(name, cmd, cwd=ROOT, env=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)
    ok = r.returncode == 0
    tail = (r.stdout + r.stderr).strip().splitlines()[-3:]
    results.append((name, ok, ' / '.join(tail)))
    return ok


def check_changelog():
    snap = latest_snapshot()
    if snap is None:
        results.append(('changelog', True, 'no snapshot yet'))
        return
    old, new = manifest_of_zip(snap), manifest_of_dir()
    watched = ('backend/app/', 'frontend/src/')
    changed = sorted(k for k in set(old) | set(new) if k.startswith(watched) and old.get(k) != new.get(k))
    old_log = (read_from(snap, 'docs/CHANGELOG.md') or b'').decode('utf-8')
    new_log = (ROOT / 'docs' / 'CHANGELOG.md').read_text(encoding='utf-8')
    added = new_log[len(old_log):] if new_log.startswith(old_log) else new_log
    missing = [k for k in changed if k not in added and k.rsplit('/', 1)[0] + '/' not in added]
    results.append(('changelog', not missing, ('not in new CHANGELOG lines: ' + ', '.join(missing[:8])) if missing else f'{len(changed)} changed file(s) logged'))


MAX_LINES = 300
CODE_DIRS = ('backend/app', 'backend/tests', 'e2e', 'frontend/src', 'scripts', 'tools')
GENERATED = {'frontend/src/data/schema.d.ts', 'frontend/src/lib/status.generated.ts'}   # written by tools, never by hand
VENDORED = 'frontend/src/components/ui/'                                                  # shadcn/ui as shipped


def check_file_size():
    """Code rule: one job per file, no hand-written file over 300 lines."""
    too_long = []
    for d in CODE_DIRS:
        for p in (ROOT / d).rglob('*'):
            rel = p.relative_to(ROOT).as_posix()
            if p.suffix not in {'.py', '.ts', '.tsx', '.ps1'} or '__pycache__' in rel or rel in GENERATED or rel.startswith(VENDORED):
                continue
            n = len(p.read_text(encoding='utf-8').splitlines())
            if n > MAX_LINES:
                too_long.append(f'{rel} ({n})')
    results.append(('file size', not too_long, ('over 300 lines: ' + ', '.join(too_long)) if too_long else f'every file <= {MAX_LINES} lines'))


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    check_file_size()
    step('doctor', [PY, 'scripts/doctor.py'])
    step('drift', [PY, 'tools/check_drift.py'])
    step('briefs', [PY, 'tools/gen_briefs.py', '--check'])
    if (ROOT / 'backend' / 'tests').exists():
        step('backend tests', [str(VENV_PY), '-m', 'pytest', '-q', '-x', '-p', 'no:cacheprovider'], cwd=ROOT / 'backend')
        step('backend lint', [str(VENV_PY), '-m', 'ruff', 'check', 'app', 'tests', '../e2e', '--no-cache'], cwd=ROOT / 'backend')
    if (ROOT / 'e2e').exists() and (ROOT / 'frontend' / 'node_modules').exists():
        step('e2e (Playwright)', [str(VENV_PY), '-m', 'pytest', '-c', 'e2e/pytest.ini', 'e2e', '-x'])   # after the backend tests: same database
    if (ROOT / 'frontend' / 'node_modules').exists():
        import os
        env = dict(os.environ, PATH=f'{NODE_DIR};' + os.environ.get('PATH', ''))
        step('frontend typecheck', ['cmd', '/c', 'npx', 'tsc', '-p', 'tsconfig.app.json', '--noEmit'], cwd=ROOT / 'frontend', env=env)
        step('vite config typecheck', ['cmd', '/c', 'npx', 'tsc', '-p', 'tsconfig.node.json', '--noEmit'], cwd=ROOT / 'frontend', env=env)
    if (ROOT / 'backend' / 'app').exists():
        step('api client', [PY, 'tools/gen_frontend.py', '--check'])
        step('erd', [PY, 'tools/erd.py', '--check'])
    rtm = [PY, 'tools/rtm.py', '--check']
    if '--gate' in sys.argv:
        rtm += ['--gate', sys.argv[sys.argv.index('--gate') + 1]]
    step('rtm', rtm)
    check_changelog()
    for name, ok, tail in results:
        print(f'{"OK  " if ok else "FAIL"}  {name:<20} {tail}')
    bad = [r for r in results if not r[1]]
    print('\nCHECK_ALL: ' + ('FAIL' if bad else 'OK'))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
