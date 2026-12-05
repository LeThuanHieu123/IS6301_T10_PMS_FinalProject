"""Start and stop the three parts of the demo: PostgreSQL, backend (FastAPI :8000), frontend (Vite :5173).
Used only by scripts/launcher.py (the double-click launcher). Backend and frontend output goes both to the launcher
window (lines tagged [BE] / [FE], so the demo can be followed live, CR-013 mục 7) and to a log file in RUN_LOGS."""
import os
import socket
import subprocess
import threading
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEVTOOLS = Path(os.environ.get('PMS_DEVTOOLS', r'D:\DevTools'))   # runtimes, DB data, logs (README, Cài đặt)
PG_CTL = DEVTOOLS / 'pgsql' / 'bin' / 'pg_ctl.exe'
PG_ISREADY = DEVTOOLS / 'pgsql' / 'bin' / 'pg_isready.exe'
PG_DATA = DEVTOOLS / 'pgdata'
PG_LOG = DEVTOOLS / 'pglog' / 'postgres.log'
NODE = DEVTOOLS / 'node' / 'node.exe'
VENV_PY = ROOT / 'backend' / '.venv' / 'Scripts' / 'python.exe'
RUN_LOGS = DEVTOOLS / 'runlogs'
BACKEND_PORT, FRONTEND_PORT = 8000, 5173
NEW_GROUP = subprocess.CREATE_NEW_PROCESS_GROUP
DETACHED = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP


def port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        return s.connect_ex(('127.0.0.1', port)) == 0


def db_running() -> bool:
    r = subprocess.run([str(PG_CTL), '-D', str(PG_DATA), 'status'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return r.returncode == 0


def _isready() -> int:
    """pg_isready: 0 takes connections, 1 says no for now (starting up or recovering: busy, not stuck), 2 no answer."""
    return subprocess.run([str(PG_ISREADY), '-h', '127.0.0.1', '-p', '5432', '-q'], stdout=subprocess.DEVNULL,
                          stderr=subprocess.DEVNULL).returncode


def db_ready(seconds: int, busy_seconds: int = 60) -> bool:
    """The server takes connections, waiting up to `seconds` while it gives no answer, up to `busy_seconds` while it
    answers "starting / recovering" (a long recovery is not cut short)."""
    begin = time.time()
    while True:
        code = _isready()
        if code == 0:
            return True
        if time.time() - begin >= (busy_seconds if code == 1 else seconds):
            return False
        time.sleep(1)


def start_db() -> bool:
    """Start PostgreSQL if it is not running. Returns True when this launcher started it (and so must stop it).
    A server that says it runs but takes no connection (stuck half shut down, e.g. after a Ctrl+C reached it while it
    was writing, 23/11/2026) is stopped hard (-m immediate; it recovers on the next start) and started again; one still
    starting up or recovering is given up to 60 s first. RuntimeError (in words for the launcher window) if it will not start."""
    if db_running():
        if db_ready(10):
            return False
        subprocess.run([str(PG_CTL), '-D', str(PG_DATA), '-m', 'immediate', '-w', 'stop'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    r = subprocess.run([str(PG_CTL), '-D', str(PG_DATA), '-l', str(PG_LOG), '-w', 'start'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, creationflags=DETACHED)
    if r.returncode != 0 or not db_ready(30):
        raise RuntimeError(f'Không bật được PostgreSQL. Xem log ở {PG_LOG}. Đóng cửa sổ này, chạy lại file .bat; '
                           'vẫn lỗi thì khởi động lại máy rồi chạy lại.')
    return True


def migrate_db() -> None:
    """Bring the database the backend will use (pms_proto) up to the code's schema with Alembic. Upgrades only add, so
    the demo data stays. Without it the tables of a new increment are missing and every page fails right after login
    (27/11/2026: goal_sheet missing after INC-5). RuntimeError (in words for the launcher window) if a migration fails."""
    RUN_LOGS.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([str(VENV_PY), '-m', 'alembic', 'upgrade', 'head'], cwd=ROOT / 'backend', env=dict(os.environ),
                       capture_output=True, text=True, encoding='utf-8', errors='replace', stdin=subprocess.DEVNULL)
    (RUN_LOGS / 'migrate.log').write_text(r.stdout + r.stderr, encoding='utf-8')
    if r.returncode != 0:
        raise RuntimeError(f'Không cập nhật được cấu trúc DB demo. Xem log ở {RUN_LOGS / "migrate.log"}.')


def stop_db() -> None:
    subprocess.run([str(PG_CTL), '-D', str(PG_DATA), '-m', 'fast', '-w', 'stop'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _tee(proc: subprocess.Popen, name: str, tag: str) -> None:
    """Copy every output line of proc to the launcher window (with its tag) and to RUN_LOGS/<name>.log."""
    RUN_LOGS.mkdir(parents=True, exist_ok=True)
    log = open(RUN_LOGS / f'{name}.log', 'w', encoding='utf-8')

    def pump():
        for line in proc.stdout:
            log.write(line)
            log.flush()
            print(time.strftime('%H:%M:%S'), tag, line.rstrip(), flush=True)
        log.close()
    threading.Thread(target=pump, daemon=True).start()


def _start(cmd: list[str], cwd: Path, env: dict, name: str, tag: str) -> subprocess.Popen:
    env = dict(env, PYTHONUNBUFFERED='1', PYTHONIOENCODING='utf-8', NO_COLOR='1', FORCE_COLOR='0')
    proc = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                            text=True, encoding='utf-8', errors='replace', creationflags=NEW_GROUP)
    _tee(proc, name, tag)
    return proc


def start_backend() -> subprocess.Popen:
    return _start([str(VENV_PY), '-m', 'uvicorn', 'app.main:app', '--port', str(BACKEND_PORT)],
                  ROOT / 'backend', dict(os.environ), 'backend', '[BE]')


def start_frontend() -> subprocess.Popen:
    """The demo serves the production build (CR-028 mục 6): React without its development checks, code minified and split
    by screen, so typing and drawers stay smooth (measured: 34 keys in the KPI drawer 6.3 s in dev vs 0.7 s built, CPU x4).
    The build takes a few seconds at each start; if it fails, or PMS_LAUNCHER_DEV=1 is set, the dev server runs instead."""
    env = dict(os.environ, PATH=f'{NODE.parent};' + os.environ.get('PATH', ''))
    vite = ROOT / 'frontend' / 'node_modules' / 'vite' / 'bin' / 'vite.js'
    port = ['--port', str(FRONTEND_PORT), '--strictPort', '--mode', 'launcher']
    if os.environ.get('PMS_LAUNCHER_DEV') != '1':
        print(time.strftime('%H:%M:%S'), '[FE] build bản chạy demo…', flush=True)
        built = subprocess.run([str(NODE), str(vite), 'build', '--mode', 'launcher', '--logLevel', 'error'], cwd=ROOT / 'frontend',
                               env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace',
                               check=False)
        if built.returncode == 0:
            return _start([str(NODE), str(vite), 'preview', *port], ROOT / 'frontend', env, 'frontend', '[FE]')
        print(time.strftime('%H:%M:%S'), '[FE] build lỗi, chạy bản dev:', built.stdout[-500:], flush=True)
    return _start([str(NODE), str(vite), *port], ROOT / 'frontend', env, 'frontend', '[FE]')


def wait_http(url: str, seconds: int) -> bool:
    end = time.time() + seconds
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status < 500:
                    return True
        except OSError:
            pass
        time.sleep(0.5)
    return False


def kill_tree(proc: subprocess.Popen | None) -> None:
    if proc is not None and proc.poll() is None:
        subprocess.run(['taskkill', '/PID', str(proc.pid), '/T', '/F'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
