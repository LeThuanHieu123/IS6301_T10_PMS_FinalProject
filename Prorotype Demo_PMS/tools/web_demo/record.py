"""Web copy of the prototype (claude.ai artifact, no server): record what the demo API answers to every GET the
screens can send, for each of the 62 demo accounts. Read only: GET requests on the demo DB, nothing is written.

  cd backend; $env:PYTHONPATH='.'; .venv\\Scripts\\python.exe ..\\tools\\web_demo\\record.py

Output frontend/web-demo/out/data.json = {accounts, bodies: {hash: body}, routes: {username: {key: [status, hash]}}}.
key = path + sorted query (empty values dropped), the same rule as frontend/web-demo/mock.ts. /api/employees is recorded once with
status=all; mock.ts filters it like services/org/directory.rows (org, dept, designation, category, status, has_account).
"""
import hashlib
import json
import sys
import time
from pathlib import Path
from urllib.parse import urlencode

from fastapi.testclient import TestClient

from app.core.auth import issue_token
from app.main import app

OUT = Path(__file__).resolve().parents[2] / 'frontend' / 'web-demo' / 'out' / 'data.json'
LISTS = ['/api/auth/me', '/api/accounts', '/api/roles/scopes', '/api/cycles', '/api/departments', '/api/designations',
         '/api/kpis', '/api/kras', '/api/notification-settings', '/api/notifications', '/api/org-units', '/api/policies',
         '/api/templates', '/api/demo/clock', '/api/demo/scenarios', '/api/demo/hrms/changesets', '/api/demo/hrms/log',
         '/api/demo/achievements']
YEARS = range(2024, 2033)          # CycleNew: ?year= (default: year of the demo clock)

client = TestClient(app)
bodies: dict[str, object] = {}


def key(path: str, query: dict | None = None) -> str:
    q = sorted((k, str(v)) for k, v in (query or {}).items() if v not in (None, ''))
    return path + ('?' + urlencode(q) if q else '')


def rows_of(body) -> list:
    if isinstance(body, list):
        return body
    if isinstance(body, dict):
        return body.get('rows') or body.get('units') or []
    return []


class User:
    def __init__(self, username: str):
        self.username = username
        self.headers = {'Authorization': f'Bearer {issue_token(username)}'}
        self.routes: dict[str, list] = {}

    def get(self, path: str, query: dict | None = None):
        k = key(path, query)
        if k in self.routes:
            return bodies[self.routes[k][1]]
        r = client.get(path, params={a: b for a, b in (query or {}).items() if b not in (None, '')}, headers=self.headers)
        body = r.json() if r.content else None
        text = json.dumps(body, ensure_ascii=False, sort_keys=True)
        h = hashlib.sha1(text.encode()).hexdigest()[:12]
        bodies.setdefault(h, body)
        self.routes[k] = [r.status_code, h]
        return body if r.status_code == 200 else None


def record(u: User) -> None:
    got = {p: u.get(p) for p in LISTS}
    if got['/api/auth/me'] is None:
        return
    for k in rows_of(got['/api/kpis']):
        u.get(f'/api/kpis/{k["kpi_code"]}')
    tpl = got['/api/templates'] or {}
    for cyc in [None, *(c['code'] for c in tpl.get('cycles', []))]:             # 2.2: every cycle of the selector (0022 B3; [] for Corporate HR, 0024 B2)
        q = {'cycle': cyc} if cyc else None
        for t in rows_of(u.get('/api/templates', q) if cyc else tpl):
            u.get(f'/api/templates/{t["template_code"]}', q)
        tab = u.get('/api/campus-requests', q) or {}                           # tab Yêu cầu sửa đổi (CR-018): groups
        for g in tab.get('groups', []):
            for r in g['requests']:
                u.get(f'/api/campus-requests/{r["req_code"]}')
    for t in rows_of(tpl):
        u.get(f'/api/templates/{t["template_code"]}/history')
    for p in rows_of(got['/api/policies']):
        u.get(f'/api/policies/{p["policy_code"]}')
        u.get(f'/api/policies/{p["policy_code"]}/history')
    for c in rows_of(got['/api/cycles']):
        u.get(f'/api/cycles/{c["id"]}')
        u.get(f'/api/cycles/{c["id"]}/history')
        for y in YEARS:
            u.get(f'/api/cycles/{c["id"]}/clone-preview', {'year': y})
    goals = u.get('/api/goal-sheets') or {}                                     # menu 3 (INC-5): every cycle of the picker
    for c in (x['code'] for x in goals.get('cycles', [])):                     # options {code, name} (decision 0024 B1)
        for g in rows_of(u.get('/api/goal-sheets', {'cycle': c})):
            if not g['goal_sheet_id']:
                continue                                                        # "Chưa giao": no goal sheet to open (CR-020)
            u.get(f'/api/goal-sheets/{g["goal_sheet_id"]}')
            u.get(f'/api/goal-sheets/{g["goal_sheet_id"]}/history')
            if g['status'] != 'Exception':
                u.get(f'/api/goal-sheets/{g["goal_sheet_id"]}/mid-year')             # tab Mid-Year (INC-6)
    for path in ('/api/my-appraisal', '/api/team-review'):                     # menu 6, menu 5 (INC-6): every cycle
        first = u.get(path) or {}
        for c in [None, *(x['code'] for x in first.get('cycles', []))]:
            body = u.get(path, {'cycle': c} if c else None) or {}
            ids = [body['goal_sheet_id']] if body.get('goal_sheet_id') else [r['goal_sheet_id'] for r in rows_of(body)]
            for gs in ids:
                u.get(f'/api/goal-sheets/{gs}/mid-year')
    people = u.get('/api/employees', {'status': 'all'})
    for e in rows_of(people):
        u.get(f'/api/employees/{e["emp_code"]}')
    for unit in rows_of(got['/api/org-units']):
        u.get('/api/org-chart', {'org': unit['org_code']})
        for d in unit.get('departments') or []:
            u.get('/api/org-chart', {'org': unit['org_code'], 'dept': d['dept_code']})


def main() -> None:
    t0 = time.time()
    accounts = client.get('/api/demo/accounts').json()
    routes = {}
    for a in accounts:
        u = User(a['username'])
        record(u)
        routes[a['username']] = u.routes
    OUT.parent.mkdir(exist_ok=True)
    data = {'accounts': accounts, 'bodies': bodies, 'routes': routes}
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    n = sum(len(r) for r in routes.values())
    print(f'{len(accounts)} accounts, {n} responses, {len(bodies)} distinct bodies, '
          f'{OUT.stat().st_size / 1e6:.1f} MB, {time.time() - t0:.0f}s')


if __name__ == '__main__':
    sys.exit(main())
