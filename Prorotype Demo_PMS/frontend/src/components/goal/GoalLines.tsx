import { useEffect, useMemo, useState } from 'react'
import { SearchX } from 'lucide-react'
import type { GoalDetail, GoalKpi, GoalKra } from '@/data/goals'
import { fold } from '@/lib/format'
import { pct } from '@/lib/weights'
import DataTable, { type Column } from '@/components/ds/DataTable'
import EmptyState from '@/components/ds/EmptyState'
import FilterBar from '@/components/ds/FilterBar'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import SearchBox from '@/components/ds/SearchBox'
import StatCard from '@/components/ds/StatCard'
import { ChangeChip } from '@/components/campus/ChangeNote'
import GoalKpiCards from '@/components/goal/GoalKpiCards'
import GoalRubricDialog from '@/components/goal/GoalRubricDialog'
import { WeightPill } from '@/components/template/TemplateKpiCards'

type Row = GoalKra & { shown: GoalKpi[] }

/** Tab "Mục tiêu" of a goal sheet (SP4 View Assigned Goal, docx 4.6), laid out like the tab KRA & KPI of 2.2: number
 *  cards (Số KRA, Số KPI, and for the employee himself "Rubric đã xem a / b", BR-15.1), a search, the KRA table (KRA
 *  weight as a pill, "Có thay đổi" after a re-apply), opening a KRA shows its KPI cards. KPI / KRA removed by the last
 *  re-apply are listed under the table. */
export default function GoalLines({ g }: { g: GoalDetail }) {
  const [q, setQ] = useState('')
  const [opened, setOpened] = useState<Set<string>>(new Set())
  const [rubric, setRubric] = useState<GoalKpi | null>(null)
  const rows: Row[] = useMemo(() => {
    const s = fold(q.trim())
    return g.kras.flatMap((k) => {
      const kraHit = !s || fold(`${k.kra_code} ${k.kra_name}`).includes(s)
      const shown = kraHit ? k.kpis : k.kpis.filter((p) => fold(`${p.kpi_code} ${p.kpi_name}`).includes(s))
      return kraHit || shown.length ? [{ ...k, shown }] : []
    })
  }, [g.kras, q])
  const openKey = q.trim() ? rows.map((r) => r.kra_code).join() : g.kras.map((k) => k.kra_code).join()
  useEffect(() => setOpened(new Set(q.trim() ? rows.map((r) => r.kra_code) : g.kras.slice(0, 1).map((k) => k.kra_code))), [openKey]) // eslint-disable-line react-hooks/exhaustive-deps
  const toggle = (r: Row) => setOpened((old) => {
    const next = new Set(old)
    if (next.has(r.kra_code)) next.delete(r.kra_code)
    else next.add(r.kra_code)
    return next
  })
  const columns: Column<Row>[] = [
    { key: 'code', header: 'Mã KRA', width: '8rem', cell: (r) => <span className="font-mono text-sm">{r.kra_code}</span> },
    { key: 'name', header: 'Tên KRA', cell: (r) => (
      <span className="inline-flex flex-wrap items-center gap-2">
        <span className="font-medium">{r.kra_name}</span>
        {(r.changed || r.kpis.some((p) => p.change)) && <ChangeChip />}
      </span>
    ) },
    { key: 'kpis', header: 'Số KPI', width: '6rem', align: 'center', cell: (r) => <span className="tabular-nums">{r.kpis.length}</span> },
    { key: 'weight', header: 'Trọng số KRA', width: '10rem', align: 'center', cell: (r) => (
      <span className="inline-flex items-center gap-2"><WeightPill value={r.kra_weight} />
        {r.old_kra_weight != null && <span className="text-xs text-muted-foreground">Old {pct(r.old_kra_weight)}</span>}</span>
    ) },
  ]
  const removed = [...g.removed_kras.map((k) => `KRA ${k.kra_code} ${k.kra_name} (${pct(k.kra_weight)})`),
    ...g.removed_kpis.map((k) => `KPI ${k.kpi_code} ${k.kpi_name} (${pct(k.weight_in_kra)} trong ${k.kra_code})`)]
  if (g.status === 'Exception') return <EmptyState icon={SearchX} title="Goal sheet chưa có mục tiêu" text={g.exception_note ?? 'Goal sheet đang Exception.'} />
  return (
    <div className="space-y-4">
      <div className={`grid gap-4 ${g.owner ? 'sm:grid-cols-3' : 'sm:grid-cols-2'}`}>
        <StatCard label="Số KRA" value={g.kra_count} hint={g.source_version ? `Bản lúc giao: ${g.source_version}` : undefined} />
        <StatCard label="Số KPI" value={g.kpi_count} hint={g.changed_count ? `${g.changed_count} mục đổi ở lần áp lại gần nhất` : 'Trọng số 2 tầng, target theo bản lúc giao'} />
        {g.owner && <StatCard label="Rubric đã xem" value={`${g.viewed_count ?? 0} / ${g.kpi_count}`}
          hint={g.viewed_count === g.kpi_count ? 'Đã xem đủ: Submit được' : 'Mở rubric của mọi KPI để Submit (BR-15.1)'} />}
      </div>
      <ListPanel toolbar={<FilterBar search={<SearchBox value={q} onChange={setQ} label="Tìm KRA hoặc KPI của goal sheet" placeholder="Tìm mã hoặc tên KRA, KPI…" />} />}>
        {rows.length === 0
          ? <PanelNote><EmptyState bare icon={SearchX} title="Không có KRA hoặc KPI nào khớp" text="Thử đổi từ khóa tìm." /></PanelNote>
          : <DataTable label="KRA của goal sheet" rows={rows} columns={columns} rowKey={(r) => r.kra_code} paged={false} resetKey={openKey} lock={2}
              expand={{ isOpen: (r) => opened.has(r.kra_code), toggle, label: (r) => r.kra_name,
                render: (r) => <GoalKpiCards kpis={r.shown} owner={g.owner} onRubric={setRubric} /> }} />}
      </ListPanel>
      {removed.length > 0 && (
        <div className="rounded-xl border border-dashed p-4 text-sm">
          <div className="mb-2 flex items-center gap-2 font-medium"><ChangeChip label="Bỏ" />Bỏ ở lần áp lại gần nhất</div>
          <ul className="list-disc space-y-1 pl-5 text-muted-foreground">{removed.map((x) => <li key={x}>{x}</li>)}</ul>
        </div>
      )}
      <GoalRubricDialog gsId={g.goal_sheet_id} kpi={rubric} owner={g.owner} onClose={() => setRubric(null)} />
    </div>
  )
}
