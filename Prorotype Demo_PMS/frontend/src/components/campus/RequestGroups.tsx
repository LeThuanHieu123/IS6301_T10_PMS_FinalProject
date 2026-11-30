import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router'
import { Inbox, SearchX } from 'lucide-react'
import { errorText } from '@/data/api'
import type { RequestGroup, RequestRow } from '@/data/campus'
import { fmt, fold } from '@/lib/format'
import { FOCUS_RING } from '@/lib/focus'
import { STATES } from '@/lib/status.generated'
import { useStampFilter } from '@/lib/useStampFilter'
import DataTable, { type Column } from '@/components/ds/DataTable'
import EmptyState from '@/components/ds/EmptyState'
import FilterBar, { type FilterField } from '@/components/ds/FilterBar'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import RowActions from '@/components/ds/RowActions'
import SearchBox from '@/components/ds/SearchBox'
import StatusTabs, { statusTabs } from '@/components/ds/StatusTabs'
import RequestTable from '@/components/campus/RequestTable'
import StatusBadge from '@/components/StatusBadge'
import { Skeleton } from '@/components/ui/skeleton'
import CountBadge from '@/components/ds/CountBadge'

type Props = { groups: RequestGroup[] | undefined; loading: boolean; error: unknown; corporate: boolean }
type Row = RequestGroup & { shown: RequestRow[] }

const ALL = { value: '', label: 'Tất cả' }

/** Number of requests waiting, as a pill: the tone of Waiting Approval when there is one (CR-018). */
export function WaitingPill({ n }: { n: number }) {
  return <CountBadge n={n} tone={n ? 'waiting' : 'plain'} />
}

/** Tab "Yêu cầu sửa đổi" of 2.2 (CR-018, DR-50) for Corporate HR (every campus) and Campus HR (his campus): one row per
 *  template (header 1: Template | Version | Số yêu cầu | Chờ duyệt | Gửi gần nhất | Status bản gốc), opening into the table
 *  of its requests (header 2, `RequestTable`). Status tabs count the requests (Waiting Approval, Approved, Rejected,
 *  Withdrawn); search by request code, template or campus; Bộ lọc: campus (Corporate HR), Tạo / Cập nhật. Templates with
 *  a request waiting are open at first (none waiting: the first one); the backend puts the campus phụ trách first (DR-06). */
export default function RequestGroups({ groups, loading, error, corporate }: Props) {
  const navigate = useNavigate()
  const [q, setQ] = useState('')
  const [org, setOrg] = useState('')
  const [status, setStatus] = useState('')
  const all = useMemo(() => groups ?? [], [groups])
  const reqs = useMemo(() => all.flatMap((g) => g.requests), [all])
  const stamp = useStampFilter(reqs)
  const [opened, setOpened] = useState<Set<string>>(new Set())
  useEffect(() => {                                   // open what waits; if nothing waits, the first template
    const waiting = all.filter((g) => g.waiting).map((g) => g.template_code)
    setOpened(new Set(waiting.length ? waiting : all.slice(0, 1).map((g) => g.template_code)))
  }, [all])
  const orgs = [...new Set(reqs.map((r) => r.org_code))].sort()
  const fields: FilterField[] = [
    ...(corporate ? [{ key: 'org', label: 'Campus', value: org, onChange: setOrg, options: [ALL, ...orgs.map((o) => ({ value: o, label: o }))] }] : []),
    ...stamp.fields,
  ]
  const found = useMemo(() => {
    const s = fold(q.trim())
    return all.map((g) => ({ ...g, shown: g.requests.filter((r) => (!s || fold(`${r.req_code} ${g.template_code} ${g.template_name} ${r.org_code} ${r.org_name}`).includes(s))
      && (!org || r.org_code === org) && stamp.match(r)) }))
  }, [all, q, org, stamp.key]) // eslint-disable-line react-hooks/exhaustive-deps
  const tabs = statusTabs(found.flatMap((g) => g.shown), STATES['Campus Request'], (r) => r.status)
  const rows: Row[] = found.map((g) => ({ ...g, shown: g.shown.filter((r) => !status || r.status === status) })).filter((g) => g.shown.length)
  const toggle = (g: Row) => setOpened((old) => {
    const next = new Set(old)
    if (next.has(g.template_code)) next.delete(g.template_code)
    else next.add(g.template_code)
    return next
  })
  const columns: Column<Row>[] = [
    { key: 'tpl', header: 'Template', cell: (g) => (
      <>
        {g.template_open
          ? <Link to={`/library/templates/${g.template_code}`} className={`rounded-sm font-medium text-foreground hover:text-primary ${FOCUS_RING}`}>{g.template_name}</Link>
          : <span className="font-medium">{g.template_name}</span>}
        <div className="mt-0.5 font-mono text-xs text-muted-foreground">{g.template_code}</div>
      </>
    ) },
    { key: 'v', header: 'Version', width: '6rem', align: 'center', cell: (g) => <span className="tabular-nums">v{g.version}</span> },
    { key: 'n', header: 'Số yêu cầu', width: '7rem', align: 'center', cell: (g) => <span className="tabular-nums">{g.shown.length}</span> },
    { key: 'wait', header: 'Chờ duyệt', width: '7rem', align: 'center', cell: (g) => <WaitingPill n={g.waiting} /> },
    { key: 'last', header: 'Gửi gần nhất', width: '8rem', cell: (g) => <span className="tabular-nums">{fmt(g.shown[0].requested_at)}</span> },
    { key: 'status', header: 'Status bản gốc', width: '9rem', cell: (g) => <StatusBadge entity="Template" status={g.template_status} /> },
  ]
  const empty = all.length === 0
  return (
    <ListPanel tabs={!loading && !error && !empty && <StatusTabs label="Lọc yêu cầu theo status" items={tabs} value={status} onChange={setStatus} />}
      toolbar={<FilterBar fields={fields} onReset={() => { setOrg(''); stamp.reset() }}
        search={<SearchBox value={q} onChange={setQ} label="Tìm yêu cầu" placeholder="Tìm mã yêu cầu, template hoặc campus…" />} />}>
      {!!error && <PanelNote><p className="text-sm text-destructive">Không tải được yêu cầu sửa đổi: {errorText(error)}</p></PanelNote>}
      {loading && <PanelNote><div className="space-y-2">{[0, 1, 2].map((i) => <Skeleton key={i} className="h-12 w-full" />)}</div></PanelNote>}
      {!loading && !error && (rows.length === 0
        ? empty
          ? <EmptyState bare icon={Inbox} title="Chưa có yêu cầu sửa đổi nào" text="Campus gửi duyệt bản campus thì yêu cầu hiện ở đây, xếp theo template." />
          : <EmptyState bare icon={SearchX} title="Không có yêu cầu nào khớp" text="Thử đổi tab status, bỏ bớt bộ lọc hoặc đổi từ khóa tìm." />
        : <DataTable<Row> label="Template có yêu cầu sửa đổi" rows={rows} columns={columns} rowKey={(g) => g.template_code} onOpen={(g) => navigate(`/library/templates/${g.template_code}`)}
            resetKey={`${status}|${q}|${org}|${stamp.key}`}
            actions={(g) => <RowActions label={g.template_code} detail={`/library/templates/${g.template_code}`} actions={[]} />}
            expand={{
              isOpen: (g) => opened.has(g.template_code), toggle, label: (g) => `yêu cầu của ${g.template_code}`,
              render: (g) => <ListPanel><RequestTable rows={g.shown} label={`Yêu cầu sửa đổi của ${g.template_code}`} paged={false} nested /></ListPanel>,
            }} />)}
    </ListPanel>
  )
}
