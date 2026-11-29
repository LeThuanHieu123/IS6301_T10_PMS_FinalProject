import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router'
import { Plus, SearchX } from 'lucide-react'
import { errorText } from '@/data/api'
import { type KpiRow, type KraRow, useKpis, useKras } from '@/data/library'
import { useKpiStatus, useKraStatus } from '@/data/useKpiStatus'
import { fold } from '@/lib/format'
import { FOCUS_RING } from '@/lib/focus'
import { useStampFilter } from '@/lib/useStampFilter'
import { STATES } from '@/lib/status.generated'
import KpiCards from '@/components/library/KpiCards'
import KpiDrawer, { type KpiDrawerOpen } from '@/components/library/KpiDrawer'
import KraDrawer from '@/components/library/KraDrawer'
import DataTable, { type Column } from '@/components/ds/DataTable'
import EmptyState from '@/components/ds/EmptyState'
import FilterBar, { type FilterField } from '@/components/ds/FilterBar'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import RowActions from '@/components/ds/RowActions'
import SearchBox from '@/components/ds/SearchBox'
import { stampColumns } from '@/components/ds/Stamps'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'

const ALL = { value: '', label: 'Tất cả' }
const opts = (xs: readonly string[]) => [ALL, ...xs.map((x) => ({ value: x, label: x }))]
type Group = { kra: KraRow; kpis: KpiRow[] }

/** Menu 2.1 KRA - KPI Library (PM-04, BR-42), laid out like the sample UI (CR-013 mục 2): a table of KRA; opening a
 *  KRA shows its KPI as cards right under it, with "Tạo KPI" for that KRA. Toolbar (CR-015 mục 2): Tạo KPI (choose the
 *  KRA in the form) left of Tạo KRA; columns and filters Tạo / Cập nhật (CR-015 mục 3); the KRA name opens its page. Corporate HR creates and edits; Campus HR
 *  reads Active KPIs only (Menu_Structure 2.1). Search and filters pick KPIs and open the KRA that hold them. */
export default function KpiLibrary() {
  const kpis = useKpis()
  const kras = useKras()
  const setStatus = useKpiStatus()
  const setKraStatus = useKraStatus()
  const [q, setQ] = useState('')
  const [status, setStatusF] = useState('')
  const [pt, setPt] = useState('')
  const [auto, setAuto] = useState('')
  const [opened, setOpened] = useState<Set<string>>(new Set())
  const [kraDrawer, setKraDrawer] = useState<KraRow | 'new' | null>(null)
  const [kpiDrawer, setKpiDrawer] = useState<KpiDrawerOpen>(null)
  const allKpis = useMemo(() => kpis.data?.rows ?? [], [kpis.data])
  const allKras = useMemo(() => kras.data?.rows ?? [], [kras.data])
  const stamp = useStampFilter([...allKras, ...allKpis])
  const fields: FilterField[] = [
    { key: 'status', label: 'Status KPI', value: status, onChange: setStatusF, options: opts(STATES.KPI) },
    { key: 'pt', label: 'Cách đo', value: pt, onChange: setPt, options: opts(['Percentage', 'Number']) },
    { key: 'auto', label: 'Auto Rating', value: auto, onChange: setAuto, options: opts(['Manual', 'Automation']) },
    ...stamp.fields,
  ]
  const filtering = !!(q.trim() || status || pt || auto || stamp.active)
  const groups: Group[] = useMemo(() => {
    const s = fold(q.trim())
    return allKras.flatMap((r) => {
      const kraHit = !!s && fold(`${r.kra_code} ${r.kra_name}`).includes(s)
      const kraStamp = stamp.active && stamp.match(r)          // a KRA made / changed by that person or month brings all its KPI
      const mine = allKpis.filter((k) => k.kra_code === r.kra_code
        && (!s || kraHit || fold(`${k.kpi_code} ${k.kpi_name}`).includes(s))
        && (!status || k.status === status) && (!pt || k.progress_type === pt) && (!auto || k.achievement_input === auto)
        && (!stamp.active || kraStamp || stamp.match(k)))
      const kraItself = (!!s || stamp.active) && (!s || kraHit) && (!stamp.active || kraStamp)   // the KRA row matches what it can
      return !filtering || mine.length > 0 || kraItself ? [{ kra: r, kpis: mine }] : []
    })
  }, [allKras, allKpis, q, status, pt, auto, filtering, stamp.key]) // eslint-disable-line react-hooks/exhaustive-deps
  // first KRA open at first; while searching / filtering every KRA that holds a match is open
  const firstCode = kras.data?.rows[0]?.kra_code
  const openKey = filtering ? groups.map((g) => g.kra.kra_code).join() : firstCode
  useEffect(() => setOpened(new Set(filtering ? groups.map((g) => g.kra.kra_code) : firstCode ? [firstCode] : [])), [openKey]) // eslint-disable-line react-hooks/exhaustive-deps
  const toggle = (g: Group) => setOpened((old) => {
    const next = new Set(old)
    if (next.has(g.kra.kra_code)) next.delete(g.kra.kra_code)
    else next.add(g.kra.kra_code)
    return next
  })
  const kpiCount = groups.reduce((n, g) => n + g.kpis.length, 0)
  const ready = kpis.isSuccess && kras.isSuccess
  const canCreate = !!kpis.data?.can_create
  const columns: Column<Group>[] = [
    { key: 'code', header: 'Mã KRA', width: '8rem', cell: (g) => <span className="font-mono text-sm">{g.kra.kra_code}</span> },
    { key: 'name', header: 'Tên KRA', cell: (g) => <Link to={`/library/kra/${g.kra.kra_code}`} className={`rounded-sm font-medium text-foreground hover:text-primary ${FOCUS_RING}`}>{g.kra.kra_name}</Link> },
    { key: 'kpis', header: 'Số KPI', width: '6rem', align: 'center', cell: (g) => <span className="tabular-nums">{g.kpis.length}</span> },
    ...stampColumns<Group>((g) => g.kra),
    { key: 'status', header: 'Status', width: '8.5rem', cell: (g) => <StatusBadge status={g.kra.status} /> },
  ]
  return (
    <div className="space-y-5">
      <PageHeader title="KRA - KPI Library" count={ready ? `${groups.length} KRA · ${kpiCount} KPI` : undefined}
        description={canCreate ? 'Danh mục KRA - KPI dùng chung cho mọi campus.' : 'Danh mục KRA - KPI dùng chung, chỉ xem; hiện các KPI đang Active.'} />
      <ListPanel toolbar={
        <FilterBar fields={fields} onReset={() => { setStatusF(''); setPt(''); setAuto(''); stamp.reset() }}
          search={<SearchBox value={q} onChange={setQ} label="Tìm KRA hoặc KPI" placeholder="Tìm mã hoặc tên KRA, KPI…" />}
          aside={<>
            {canCreate && <Button variant="outline" onClick={() => setKpiDrawer({ mode: 'new' })}><Plus className="size-4" />Tạo KPI</Button>}
            {kras.data?.can_create && <Button onClick={() => setKraDrawer('new')}><Plus className="size-4" />Tạo KRA</Button>}
          </>} />
      }>
        {(kpis.isError || kras.isError) && <PanelNote><p className="text-sm text-destructive">Không tải được KRA - KPI: {errorText(kpis.error ?? kras.error)}</p></PanelNote>}
        {(kpis.isLoading || kras.isLoading) && <PanelNote><div className="space-y-2">{[0, 1, 2, 3].map((i) => <Skeleton key={i} className="h-12 w-full" />)}</div></PanelNote>}
        {ready && (groups.length === 0
          ? <EmptyState bare icon={SearchX} title="Không có KRA hoặc KPI nào khớp" text="Thử bỏ bớt bộ lọc hoặc đổi từ khóa tìm." />
          : <DataTable label="Danh sách KRA" rows={groups} columns={columns} rowKey={(g) => g.kra.kra_code} resetKey={openKey} lock={2}
              actions={(g) => <RowActions label={g.kra.kra_code} detail={`/library/kra/${g.kra.kra_code}`} note={g.kra.blocked.inactivate} actions={[
                ...(g.kra.allowed_actions.includes('edit') ? [{ key: 'edit', label: 'Sửa', onClick: () => setKraDrawer(g.kra) }] : []),
                ...(g.kra.allowed_actions.includes('activate') ? [{ key: 'activate', label: 'Kích hoạt', onClick: () => setKraStatus(g.kra.kra_code, 'activate') }] : []),
                ...(g.kra.allowed_actions.includes('inactivate') ? [{ key: 'inactivate', label: 'Hủy kích hoạt', onClick: () => setKraStatus(g.kra.kra_code, 'inactivate') }] : []),
              ]} />}
              expand={{
                isOpen: (g) => opened.has(g.kra.kra_code), toggle, label: (g) => g.kra.kra_name,
                // an Inactive KRA takes no new KPI: no button (review CR-015 F2, same as the KRA page)
                render: (g) => <KpiCards kpis={g.kpis} canCreate={canCreate && g.kra.addable} onNew={() => setKpiDrawer({ mode: 'new', kra: g.kra.kra_code })}
                  onEdit={(k) => setKpiDrawer({ mode: 'edit', code: k.kpi_code })} onStatus={(k, to) => setStatus(k.kpi_code, to)} />,
              }} />)}
      </ListPanel>
      <KraDrawer open={kraDrawer} onClose={() => setKraDrawer(null)} />
      <KpiDrawer open={kpiDrawer} onClose={() => setKpiDrawer(null)} />
    </div>
  )
}
