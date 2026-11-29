"""P3 smoke scenario (design 04 §8): reset-demo, then advance the clock through many days. Runs last (zz) because
reset rebuilds the schema; the database is left freshly seeded for the next run.
The HTTP test uses real sessions (no transaction override): it caught a self-deadlock (request session holding locks
while reset-demo drops the schema)."""
import datetime as dt

from fastapi.testclient import TestClient

from app.core import clock
from app.core.config import settings
from app.data.db import SessionLocal
from app.data.seed.loader import EXPECTED_L0, count_l0
from app.main import app
from app.scenarios import registry


def test_smoke_scenario_resets_and_advances():
    out = registry.run('S-SMOKE')
    assert out['today'] == '2026-03-01'
    with SessionLocal() as db:
        assert clock.today(db) == dt.date(2026, 3, 1)
        assert count_l0(db) == EXPECTED_L0


def test_scenario_and_reset_through_http_do_not_block():
    with TestClient(app) as c:
        token = c.post('/api/auth/login', json={'username': 'quan.cm.022@growthgroup.demo', 'password': settings.demo_password}).json()['token']
        h = {'Authorization': f'Bearer {token}'}
        r = c.post('/api/demo/scenarios/S-SMOKE', headers=h)
        assert r.status_code == 200 and r.json()['today'] == '2026-03-01'
        r = c.post('/api/demo/scenarios/NOPE', headers=h)
        assert r.status_code == 404 and r.json()['code'] == 'NOT_FOUND'
        token = c.post('/api/auth/login', json={'username': 'quan.cm.022@growthgroup.demo', 'password': settings.demo_password}).json()['token']
        r = c.post('/api/demo/reset', headers={'Authorization': f'Bearer {token}'})
        assert r.status_code == 200 and r.json()['today'] == '2026-01-01'
    with SessionLocal() as db:
        assert clock.today(db) == dt.date(2026, 1, 1)
