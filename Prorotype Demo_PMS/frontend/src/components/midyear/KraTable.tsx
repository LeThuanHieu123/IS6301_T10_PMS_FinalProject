import { memo, useState } from 'react'
import type { MidYear, MyKra, Side } from '@/data/midyear'
import { phaseOf } from '@/data/yearend'
import { doneOf } from '@/lib/review'
import CountBadge from '@/components/ds/CountBadge'
import DataTable, { type Column } from '@/components/ds/DataTable'
import ListPanel from '@/components/ds/ListPanel'
import KpiTable, { type OpenKpi } from '@/components/midyear/KpiTable'
import { WeightPill } from '@/components/template/TemplateKpiCards'

type Props = { b: MidYear; editing: Side | null; errors: Record<string, string>; onOpen: OpenKpi }

const ratio = (done: number | null, total: number) => (done === null ? <span className="text-muted-foreground">—</span> : <span className="tabular-nums">{done} / {total}</span>)

/** Tab KPI of the Mid-Year review (decision 0027 B5, like the library list): one row per KRA (KRA with its code under it,
 *  weight, number of KPI, how many KPI each side rated, comments), a row opens its KPI table. Up to 3 KRA start open.
 *  The sides' counts are "—" for a side the reader may not see yet (BR-36.7). */
function KraTable({ b, editing, errors, onOpen }: Props) {
  const [opened, setOpened] = useState<Set<string>>(() => new Set(b.kras.length <= 3 ? b.kras.map((k) => k.kra_code) : []))
  const toggle = (k: MyKra) => setOpened((old) => {
    const next = new Set(old)
    if (next.has(k.kra_code)) next.delete(k.kra_code)
    else next.add(k.kra_code)
    return next
  })
  const all: Column<MyKra>[] = [
    { key: 'kra', header: 'KRA', wrap: true, cell: (k) => (
      <>
        <span className="font-medium">{k.kra_name}</span>
        {k.kpis.some((p) => errors[p.kpi_code]) && <span role="alert" className="ml-2 inline-flex h-5 items-center rounded-full bg-destructive/10 px-2 align-middle text-xs font-medium text-destructive">
          {k.kpis.filter((p) => errors[p.kpi_code]).length} KPI cần bổ sung</span>}
        <div className="mt-0.5 font-mono text-xs text-muted-foreground">{k.kra_code}</div>
      </>
    ) },
    { key: 'weight', header: 'Trọng số', width: '8rem', align: 'center', cell: (k) => <WeightPill value={k.kra_weight} /> },
    { key: 'count', header: 'Số KPI', width: '6rem', align: 'center', cell: (k) => <span className="tabular-nums">{k.kpis.length}</span> },
    { key: 'self', header: 'Tự đánh giá', width: '8rem', align: 'center', cell: (k) => ratio(doneOf(k, 'Employee'), k.kpis.length) },
    { key: 'l1', header: 'L1 đánh giá', width: '8rem', align: 'center', cell: (k) => ratio(doneOf(k, 'L1'), k.kpis.length) },
    { key: 'talk', header: 'Comment', width: '6.5rem', align: 'center', cell: (k) => {
      const n = k.kpis.reduce((s, p) => s + p.comment_count, 0)
      return n > 0 ? <CountBadge n={n} /> : <span className="text-muted-foreground">—</span>
    } },
  ]
  const columns = all.filter((c) => c.key !== 'talk' || phaseOf(b) === 'MY')       // Year-End has no comments (BR-37.1)
  return (
    <ListPanel>
      <DataTable<MyKra> label="KRA của goal sheet" rows={b.kras} columns={columns} rowKey={(k) => k.kra_code} paged={false} lock={2}
        onOpen={toggle}
        expand={{ isOpen: (k) => opened.has(k.kra_code), toggle, label: (k) => k.kra_name,
          render: (k) => <ListPanel><KpiTable b={b} kra={k} editing={editing} errors={errors} onOpen={onOpen} /></ListPanel> }} />
    </ListPanel>
  )
}

// memo: typing in a KPI drawer re-renders the page, not this part (CR-028 mục 6)
export default memo(KraTable)
