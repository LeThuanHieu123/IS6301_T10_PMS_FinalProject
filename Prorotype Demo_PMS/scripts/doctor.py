"""Environment check, the first step of every session: python scripts/doctor.py

Exit code 1 when any check FAILs. Warnings do not fail.
"""
import hashlib
import json
import os
import shutil
import socket
import subprocess
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUSINESS_DOCS = ROOT.parent / 'Buiness Docs'   # repo root: 'Buiness Docs' sits next to 'Prorotype Demo_PMS'
DEVTOOLS = Path(os.environ.get('PMS_DEVTOOLS', r'D:\DevTools'))   # runtimes, DB data, snapshots (README, Cài đặt)
NODE_DIR = DEVTOOLS / 'node'
PG_BIN = DEVTOOLS / 'pgsql' / 'bin'
PG_DATA = DEVTOOLS / 'pgdata'
APP_PW = DEVTOOLS / 'secrets' / 'pg_app.pw'
SNAP_DIR = DEVTOOLS / 'snapshots'
DOCX = BUSINESS_DOCS / 'PMS_Dinh_huong_Do_an_PTTK_HTTT_NC.docx'
XLSX = BUSINESS_DOCS / 'Master Data_đồ án' / 'PMS_Master_Data_Mau.xlsx'
ENV_FILE = ROOT / 'backend' / '.env'
REVIEWER = ROOT / 'reviewer' / 'pms-reviewer.md'
LOCK = ROOT / 'spec' / 'SOURCE.lock'
DBS = ('pms_proto', 'pms_review', 'pms_test')

rows = []


def check(name, status, detail=''):
    rows.append((name, status, detail))


def run(cmd, env=None):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=60)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def app_password():
    """Password of the DB user pms_app: the secrets file if there is one, else the one in backend/.env."""
    if APP_PW.exists():
        return APP_PW.read_text().strip()
    lines = ENV_FILE.read_text(encoding='utf-8').splitlines() if ENV_FILE.exists() else []
    url = next((ln.split('=', 1)[1].strip() for ln in lines if ln.startswith('DATABASE_URL=')), '')
    return urllib.parse.urlsplit(url).password if url else None


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    env = dict(os.environ, PATH=f'{NODE_DIR};{PG_BIN};' + os.environ.get('PATH', ''))

    check('Python >= 3.12', 'OK' if sys.version_info >= (3, 12) else 'FAIL', sys.version.split()[0])

    rc, out = run([str(NODE_DIR / 'node.exe'), '--version'], env)
    check('Node v24', 'OK' if rc == 0 and out.startswith('v24.') else 'FAIL', out)
    rc, out = run(['cmd', '/c', str(NODE_DIR / 'npm.cmd'), '--version'], env)
    check('npm', 'OK' if rc == 0 else 'FAIL', out.splitlines()[-1] if out else '')

    rc, out = run([str(PG_BIN / 'pg_ctl.exe'), '-D', str(PG_DATA), 'status'], env)
    check('PostgreSQL running', 'OK' if rc == 0 else 'FAIL',
          'running' if rc == 0 else 'start it: scripts/db-start.ps1')
    with socket.socket() as s:
        s.settimeout(2)
        port_ok = s.connect_ex(('127.0.0.1', 5432)) == 0
    check('Port 5432', 'OK' if port_ok else 'FAIL')

    password = app_password()
    if password:
        penv = dict(env, PGPASSWORD=password)
        for db in DBS:
            rc, out = run([str(PG_BIN / 'psql.exe'), '-h', 'localhost', '-U', 'pms_app', '-d', db, '-Atc',
                           "select split_part(version(), ' ', 2) || ' ' || current_setting('TimeZone')"], penv)
            check(f'DB {db}', 'OK' if rc == 0 and out.startswith('18.') else 'FAIL', out)
    else:
        check('DB password', 'FAIL', f'neither {APP_PW} nor DATABASE_URL in {ENV_FILE}')

    for drive, minimum in ((d, 10) for d in sorted({'C:\\', DEVTOOLS.anchor}) if Path(d).exists()):
        free = shutil.disk_usage(drive).free / 1e9
        check(f'Free space {drive}', 'OK' if free >= minimum else 'WARN', f'{free:.1f} GB')

    for label, p in (('docx', DOCX), ('xlsx', XLSX)):
        check(f'Source {label}', 'OK' if p.exists() else 'FAIL', sha256(p)[:16] if p.exists() else str(p))
    if LOCK.exists():
        lock = json.loads(LOCK.read_text(encoding='utf-8'))
        same = all(p.exists() and lock.get(k, {}).get('sha256') == sha256(p) for k, p in (('docx', DOCX), ('xlsx', XLSX)))
        check('spec/SOURCE.lock', 'OK' if same else 'FAIL',
              'matches docx / xlsx' if same else 'docx / xlsx changed: run tools/check_drift.py')
    else:
        check('spec/SOURCE.lock', 'WARN', 'not created yet (P1)')

    check('Reviewer agent', 'OK' if REVIEWER.exists() else 'FAIL', str(REVIEWER))
    SNAP_DIR.mkdir(parents=True, exist_ok=True)
    snaps = sorted(SNAP_DIR.glob('*.zip'))
    check('Latest snapshot', 'OK' if snaps else 'WARN', snaps[-1].name if snaps else 'none yet')

    width = max(len(r[0]) for r in rows)
    for name, status, detail in rows:
        print(f'{status:4}  {name:<{width}}  {detail}')
    failed = [r for r in rows if r[1] == 'FAIL']
    print('\nDOCTOR: ' + ('FAIL' if failed else 'OK'))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
