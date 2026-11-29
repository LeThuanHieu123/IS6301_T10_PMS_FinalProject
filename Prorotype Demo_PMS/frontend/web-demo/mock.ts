// Web copy of the prototype (claude.ai artifact, no server): answers /api/* from what tools/web_demo/record.py
// recorded on the demo DB, per demo account. Read only: every save answers 409 WEB-DEMO, nothing changes.
// The recording comes gzipped and base64 inside the bundle (vite.web.config.ts, module virtual:web-demo-data: 18 MB of
// JSON is about 1 MB packed, under the 16 MB a published file may have) and is unpacked once when the page opens.
// @ts-expect-error virtual module made by vite.web.config.ts at build time
import packed from 'virtual:web-demo-data'

type Rec = [number, string]
type Data = {
  accounts: unknown[]
  bodies: Record<string, unknown>
  routes: Record<string, Record<string, Rec>>
}
type Row = Record<string, unknown>

let D: Data = { accounts: [], bodies: {}, routes: {} }

async function unpack(b64: string): Promise<Data> {
  const bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0))
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
  return JSON.parse(await new Response(stream).text()) as Data
}

const ready = unpack(packed as string).then((d) => { D = d })
const PREFIX = 'web-demo.'
const READ_ONLY = { code: 'WEB-DEMO', message: 'Bản xem trên web chỉ để xem, không lưu được. Thao tác sửa / lưu chạy trên bản local.' }
const NO_LOGIN = { code: 'AUTH', message: 'Tài khoản này không đăng nhập được (tài khoản bị khóa hoặc nhân viên đã nghỉ)' }

const json = (status: number, body: unknown) =>
  new Response(body === undefined ? null : JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } })

/** Query without empty values, sorted by name: the same key as record.py. */
function clean(params: URLSearchParams): [string, string][] {
  return [...params.entries()].filter(([, v]) => v !== '' && v !== 'null' && v !== 'undefined')
    .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0))
}

function key(path: string, params: URLSearchParams): string {
  const q = clean(params)
  return q.length ? `${path}?${new URLSearchParams(q).toString()}` : path
}

/** 7.2 Employee Directory: same filters as backend services/org/directory.rows, applied to the status=all list. */
function employees(user: string, params: URLSearchParams): Response {
  const rec = D.routes[user]['/api/employees?status=all']
  if (!rec || rec[0] !== 200) return rec ? json(rec[0], D.bodies[rec[1]]) : json(404, READ_ONLY)
  const body = D.bodies[rec[1]] as { rows: Row[] }
  const p = Object.fromEntries(clean(params))
  const status = p.status ?? 'Active'
  const rows = body.rows.filter((r) => (status === 'all' || r.status === status)
    && (!p.org || r.org_code === p.org) && (!p.dept || r.dept_code === p.dept)
    && (!p.designation || r.designation_code === p.designation) && (!p.category || r.category === p.category)
    && (p.has_account === undefined || String(r.has_account) === p.has_account))
  return json(200, { ...body, rows })
}

async function signIn(req: Request): Promise<Response> {
  const body = (await req.json().catch(() => ({}))) as { username?: string }
  const name = String(body.username ?? '').trim().toLowerCase()
  const me = D.routes[name]?.['/api/auth/me']
  return me && me[0] === 200 ? json(200, { token: PREFIX + name }) : json(401, NO_LOGIN)
}

async function handle(req: Request, path: string, params: URLSearchParams): Promise<Response> {
  const auth = req.headers.get('Authorization') ?? ''
  const user = auth.startsWith(`Bearer ${PREFIX}`) ? auth.slice(`Bearer ${PREFIX}`.length) : null
  if (req.method === 'POST' && path === '/api/auth/login') return signIn(req)
  if (req.method === 'GET' && path === '/api/demo/accounts') return json(200, D.accounts)
  if (!user || !D.routes[user]) return json(401, { code: 'AUTH', message: 'Chưa đăng nhập' })
  if (req.method === 'POST' && path === '/api/demo/switch-user') return signIn(req)
  if (req.method === 'POST' && /^\/api\/notifications\/\d+\/read$/.test(path)) return json(200, { updated: 0 })
  if (req.method !== 'GET') return json(409, READ_ONLY)
  if (path === '/api/employees') return employees(user, params)
  const rec = D.routes[user][key(path, params)]
  if (!rec) {
    console.warn('[web demo] chưa ghi:', key(path, params))
    return json(404, { code: 'WEB-DEMO', message: 'Bản xem web chưa có dữ liệu này' })
  }
  return json(rec[0], D.bodies[rec[1]])
}

/** Route every request whose URL holds /api/ to the recorded answers; anything else goes to the real fetch. */
export function install(): void {
  const real = window.fetch.bind(window)
  window.fetch = async (input: RequestInfo | URL, init?: RequestInit) => {
    const req = new Request(input, init)
    const at = req.url.indexOf('/api/')
    if (at < 0) return real(input, init)
    const url = new URL(req.url.slice(at), 'http://web-demo')
    await ready                                                   // the recording is unpacked before the first answer
    return handle(req, url.pathname, url.searchParams)
  }
}
