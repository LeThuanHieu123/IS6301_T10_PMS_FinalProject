"""E2E (plan section 8, rule 5): Playwright with the machine's Edge, against a backend on :8011 and a Vite dev server
on :5181 (`--mode e2e` proxies /api to :8011). The database is pms_test (or PMS_DB if set, e.g. 'review' for the reviewer),
reset before every test. Run from the project root, not at the same time as the backend tests (same database):
    backend/.venv/Scripts/python.exe -m pytest -c e2e/pytest.ini e2e
The demo password is read from backend/.env through the backend settings and is never printed.
Never the demo database: PMS_DB other than test / review is replaced by test, as in backend/tests."""
import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest
from playwright.sync_api import Page, sync_playwright
from sqlalchemy.exc import OperationalError

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / 'backend'
if os.environ.get('PMS_DB') not in ('test', 'review'):   # never pms_proto: reset_demo() would wipe the demo data
    os.environ['PMS_DB'] = 'test'                         # must be set before app modules are imported
sys.path.insert(0, str(BACKEND))
from app.core.config import settings  # noqa: E402
from app.data.seed.reset import reset_demo  # noqa: E402

API, WEB = 'http://127.0.0.1:8011', 'http://localhost:5181'
NODE = Path(os.environ.get('PMS_DEVTOOLS', r'D:\DevTools')) / 'node' / 'node.exe'


def _up(url: str, secs: int = 90) -> bool:
    end = time.time() + secs
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=2):
                return True
        except (urllib.error.URLError, OSError):
            time.sleep(0.5)
    return False


def _busy(port: int) -> bool:
    try:                                            # 'localhost' tries both IPv4 and IPv6 (Vite may listen on ::1)
        socket.create_connection(('localhost', port), timeout=1).close()
        return True
    except OSError:
        return False


def _kill(p: subprocess.Popen) -> None:
    subprocess.run(['taskkill', '/T', '/F', '/PID', str(p.pid)], capture_output=True)


def _reset() -> None:
    """reset_demo(), tried again when a request the last page left running on the E2E backend still reads a table:
    Postgres then ends the DROP SCHEMA as a deadlock and rolls it back (one transaction), the request finishes, and the
    next try goes through."""
    for attempt in range(3):
        try:
            reset_demo()
            return
        except OperationalError as e:
            if 'deadlock' not in str(e) or attempt == 2:
                raise
            time.sleep(1)


@pytest.fixture(scope='session')
def servers():
    busy = [p for p in (8011, 5181) if _busy(p)]
    assert not busy, f'Port {busy} already in use: stop that server first, E2E must not run against it'
    _reset()
    quiet = {'stdout': subprocess.DEVNULL, 'stderr': subprocess.DEVNULL}
    be = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'app.main:app', '--port', '8011', '--app-dir', str(BACKEND)],
                          env=dict(os.environ), **quiet)
    vite = ROOT / 'frontend' / 'node_modules' / 'vite' / 'bin' / 'vite.js'
    fe = subprocess.Popen([str(NODE), str(vite), str(ROOT / 'frontend'), '--port', '5181', '--strictPort', '--mode', 'e2e'], **quiet)
    try:
        assert _up(API + '/api/health') and _up(WEB + '/'), 'E2E servers did not start (ports 8011 / 5181 busy?)'
        assert be.poll() is None and fe.poll() is None, 'E2E server exited right after start'
        yield
    finally:
        _kill(fe)
        _kill(be)


@pytest.fixture(scope='session')
def browser(servers):
    with sync_playwright() as p:
        b = p.chromium.launch(channel='msedge')
        yield b
        b.close()


@pytest.fixture
def page(browser):
    _reset()                                        # every test starts from the seed (clock 01/01/2026)
    ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
    pg = ctx.new_page()
    errors: list[str] = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    yield pg
    ctx.close()
    assert not errors, f'JavaScript errors on the page: {errors}'


def api(path: str, body: dict | None = None, token: str | None = None):
    headers = {'Content-Type': 'application/json', **({'Authorization': f'Bearer {token}'} if token else {})}
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body is not None else None, headers=headers)
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def username(emp_code: str) -> str:
    return next(a['username'] for a in api('/api/demo/accounts') if a['emp_code'] == emp_code)


def token(emp_code: str) -> str:
    return api('/api/auth/login', {'username': username(emp_code), 'password': settings.demo_password})['token']


@pytest.fixture
def login(page: Page):
    """login(emp_code, path) → signed-in page at path (the token goes into sessionStorage like the login screen does)."""
    def go(emp_code: str, path: str = '/') -> str:
        tok = token(emp_code)
        page.goto(WEB + '/')
        page.evaluate('t => sessionStorage.setItem("pms.token", t)', tok)
        page.goto(WEB + path)
        page.wait_for_load_state('networkidle')
        return tok
    return go


@pytest.fixture
def demo_password() -> str:
    return settings.demo_password


def menu(page: Page, label: str, item: str | None = None):
    """CR-013: every row, card and detail header has one ⋮ button (aria-label "Thao tác: <label>") that opens a menu of
    words. Opens it; with `item`, clicks that menu item. Returns the open menu."""
    page.get_by_role('button', name=re.compile(rf'^Thao tác: {re.escape(label)}')).click()
    m = page.get_by_role('menu')
    if item:
        m.get_by_role('menuitem', name=item, exact=True).click()
    return m
