import { useEffect, useMemo, useState } from 'react'
import { Info, SearchX } from 'lucide-react'
import type { KpiRow, KraRow } from '@/data/library'
import { fold } from '@/lib/format'
import DataTable, { type Column } from '@/components/ds/DataTable'
import EmptyState from '@/components/ds/EmptyState'
import RichText from '@/components/ds/RichText'
import SearchBox from '@/components/ds/SearchBox'
import StatusBadge from '@/components/StatusBadge'
import { Checkbox } from '@/components/ui/checkbox'

type Props = { kras: KraRow[]; kpis: KpiRow[]; inTemplate: Set<string>; picked: string[]; onToggle: (code: string) => void }
type Group = { kra: KraRow; kpis: KpiRow[] }

/** Step 1 of "Thêm KRA & KPI" (CR-015 mục 7, like the sample UI): the KRA of the library that can go into a template
 *  (Active, CR-014) with their Active KPI (BR-01.1); open a KRA to tick its KPI cards. A KPI already in the template is
 *  ticked and off ("Đã có trong template"). */
export default function AddKpiPick({ kras, kpis, inTemplate, picked, onToggle }: Props) {
  const [q, setQ] = useState('')
  const [opened, setOpened] = useState<Set<string>>(new Set())
  const groups: Group[] = useMemo(() => {
    const s = fold(q.trim())
    return kras.filter((k) => k.addable).flatMap((r) => {
      const hit = !s || fold(`${r.kra_code} ${r.kra_name}`).includes(s)
      const mine = kpis.filter((k) => k.kra_code === r.kra_code && k.addable && (hit || fold(`${k.kpi_code} ${k.kpi_name}`).includes(s)))
      return mine.length ? [{ kra: r, kpis: mine }] : []
    })
  }, [kras, kpis, q])
  const openKey = q.trim() ? groups.map((g) => g.kra.kra_code).join() : groups[0]?.kra.kra_code ?? ''
  useEffect(() => setOpened(new Set(q.trim() ? groups.map((g) => g.kra.kra_code) : groups[0] ? [groups[0].kra.kra_code] : [])), [openKey]) // eslint-disable-line react-hooks/exhaustive-deps
  const toggle = (g: Group) => setOpened((old) => {
    const next = new Set(old)
    if (next.has(g.kra.kra_code)) next.delete(g.kra.kra_code)
    else next.add(g.kra.kra_code)
    return next
  })
  const columns: Column<Group>[] = [
    { key: 'code', header: 'Mã KRA', width: '8rem', cell: (g) => <span className="font-mono text-sm">{g.kra.kra_code}</span> },
    { key: 'name', header: 'Tên KRA', cell: (g) => <span className="font-medium">{g.kra.kra_name}</span> },
    { key: 'kpis', header: 'KPI chọn được', width: '8rem', align: 'center', cell: (g) => <span className="tabular-nums">{g.kpis.length}</span> },
    { key: 'picked', header: 'Đã chọn', width: '7rem', align: 'center', cell: (g) => {
      const n = g.kpis.filter((k) => picked.includes(k.kpi_code)).length
      return <span className={`tabular-nums ${n ? 'font-semibold text-primary' : 'text-muted-foreground'}`}>{n}</span>
    } },
  ]
  const card = (k: KpiRow) => {
    const already = inTemplate.has(k.kpi_code)
    const on = already || picked.includes(k.kpi_code)
    const id = `ak-pick-${k.kpi_code}`
    return (
      <li key={k.kpi_code} className={`flex flex-col gap-3 rounded-xl border bg-card p-5 shadow-xs ${on && !already ? 'border-primary ring-1 ring-primary/30' : ''}`}>
        <div className="flex items-start gap-3">
          <label htmlFor={id} className="min-w-0 flex-1 cursor-pointer text-base font-semibold">{k.kpi_name}</label>
          <StatusBadge entity="KPI" status={k.status} />
          <Checkbox id={id} checked={on} disabled={already} onCheckedChange={() => onToggle(k.kpi_code)} aria-label={`Chọn ${k.kpi_code} ${k.kpi_name}`} className="mt-1 size-5" />
        </div>
        <RichText value={k.description} lines={2} className="min-h-10 text-sm text-muted-foreground" />
        <dl className="grid grid-cols-3 gap-x-4 gap-y-3 border-t pt-3">
          <div><dt className="text-sm text-muted-foreground">Mã KPI</dt><dd className="mt-1 font-mono text-value">{k.kpi_code}</dd></div>
          <div><dt className="text-sm text-muted-foreground">Target</dt><dd className="mt-1 text-value tabular-nums">{k.target}{k.unit && <span className="text-muted-foreground"> {k.unit}</span>}</dd></div>
          <div><dt className="text-sm text-muted-foreground">Cách đo</dt><dd className="mt-1 text-value">{k.progress_type}</dd></div>
        </dl>
        {already && <p className="text-xs text-muted-foreground">Đã có trong template</p>}
      </li>
    )
  }
  return (
    <div className="space-y-4">
      <p className="flex items-start gap-2 text-sm text-tertiary"><Info aria-hidden className="mt-0.5 size-4 shrink-0" />
        Chỉ có KRA Active và KPI Active của library (BR-01.1, CR-014). KPI đã có trong template được đánh dấu sẵn.</p>
      <SearchBox value={q} onChange={setQ} label="Tìm KRA hoặc KPI trong library" placeholder="Tìm mã hoặc tên KRA, KPI…" />
      <div className="overflow-hidden rounded-xl border">
        {groups.length === 0
          ? <EmptyState bare icon={SearchX} title="Không có KRA hoặc KPI nào khớp" text="Thử đổi từ khóa tìm." />
          : <DataTable label="KRA trong library" rows={groups} columns={columns} rowKey={(g) => g.kra.kra_code} paged={false} resetKey={openKey} lock={2}
              expand={{ isOpen: (g) => opened.has(g.kra.kra_code), toggle, label: (g) => g.kra.kra_name,
                render: (g) => <ul className="grid gap-4 lg:grid-cols-2" aria-label={`KPI của ${g.kra.kra_code}`}>{g.kpis.map(card)}</ul> }} />}
      </div>
    </div>
  )
}
