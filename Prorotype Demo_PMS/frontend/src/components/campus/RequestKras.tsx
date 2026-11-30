import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import type { RequestDetail } from '@/data/campus'
import type { KpiLine, KraLine } from '@/data/templates'
import { FOCUS_RING } from '@/lib/focus'
import { pct } from '@/lib/weights'
import DataTable, { type Column } from '@/components/ds/DataTable'
import ListPanel from '@/components/ds/ListPanel'
import RowActions from '@/components/ds/RowActions'
import StatCard from '@/components/ds/StatCard'
import ChangeNote, { CHANGED_FRAME, ChangeChip } from '@/components/campus/ChangeNote'
import RubricViewDialog from '@/components/template/RubricViewDialog'
import TemplateKpiCards, { WeightPill } from '@/components/template/TemplateKpiCards'

const touched = (k: KraLine) => !!k.change || k.removed_kpis.length > 0 || k.kpis.some((p) => p.change || p.rubric_change)

/** Tab "KRA & KPI" of a campus request (CR-018, decision 0018 B4): the whole template the campus proposes, laid out like
 *  the tab of a template (number cards, KRA table opening into KPI cards). What the request changes is marked: chip "Có
 *  thay đổi" on the KRA row, the KRA weight New / Old at the top of the opened KRA, KPI cards framed with their New / Old,
 *  KPI and KRA the campus drops as dashed cards "Bỏ". KRA with a change are open at first; the rest can be opened. */
export default function RequestKras({ r }: { r: RequestDetail }) {
  const navigate = useNavigate()
  const t = r.template
  const [opened, setOpened] = useState<Set<string>>(() => new Set(t.kras.filter(touched).map((k) => k.kra_code)))
  const [rubric, setRubric] = useState<KpiLine | null>(null)
  const kpiCount = t.kras.reduce((n, k) => n + k.kpis.length, 0)
  const toggle = (k: KraLine) => setOpened((old) => {
    const next = new Set(old)
    if (next.has(k.kra_code)) next.delete(k.kra_code)
    else next.add(k.kra_code)
    return next
  })
  const columns: Column<KraLine>[] = [
    { key: 'code', header: 'Mã KRA', width: '8rem', cell: (k) => <span className="font-mono text-sm">{k.kra_code}</span> },
    { key: 'name', header: 'Tên KRA', cell: (k) => (
      <span className="inline-flex flex-wrap items-center gap-2">
        <Link to={`/library/kra/${k.kra_code}`} className={`rounded-sm font-medium text-foreground hover:text-primary ${FOCUS_RING}`}>{k.kra_name}</Link>
        {touched(k) && <ChangeChip />}
      </span>
    ) },
    { key: 'kpis', header: 'Số KPI', width: '6rem', align: 'center', cell: (k) => <span className="tabular-nums">{k.kpis.length}</span> },
    { key: 'weight', header: 'Trọng số KRA', width: '8.5rem', align: 'center', cell: (k) => <WeightPill value={k.kra_weight} /> },
  ]
  const removed = (x: RequestDetail['template']['removed_kras'][number]) => (
    <li key={x.key} className={`rounded-xl border border-dashed bg-card p-4 ${CHANGED_FRAME}`}><ChangeNote change={x} removed /></li>
  )
  return (
    <div className="space-y-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <StatCard label="Số KRA" value={t.kras.length} hint={`Bản ${r.org_code} đề xuất, trên nền bản gốc v${r.base_version}`} />
        <StatCard label="Số KPI (tổng trọng số KRA)" value={`${kpiCount} (${pct(t.kra_total)})`} hint={`Tổng trọng số hiệu lực ${pct(t.effective_total)}`} />
      </div>
      {t.removed_kras.length > 0 && <ul aria-label="KRA campus bỏ" className="grid gap-3 lg:grid-cols-2">{t.removed_kras.map(removed)}</ul>}
      <ListPanel>
        <DataTable<KraLine> label={`KRA của template trong ${r.req_code}`} rows={t.kras} columns={columns} rowKey={(k) => k.kra_code} paged={false} lock={2} onOpen={(k) => navigate(`/library/kra/${k.kra_code}`)}
          actions={(k) => <RowActions label={k.kra_code} detail={`/library/kra/${k.kra_code}`} actions={[]} />}
          expand={{
            isOpen: (k) => opened.has(k.kra_code), toggle, label: (k) => k.kra_name,
            render: (k) => (
              <div className="space-y-4">
                {k.change && <div className={`rounded-xl border bg-card p-4 ${CHANGED_FRAME}`}><ChangeNote change={k.change} /></div>}
                <p className="text-sm text-muted-foreground">Tổng trọng số KPI trong KRA: {pct(k.kpi_total)}</p>
                <TemplateKpiCards kpis={k.kpis} onRubric={setRubric} onActivate={() => undefined} />
                {k.removed_kpis.length > 0 && <ul aria-label={`KPI campus bỏ khỏi ${k.kra_code}`} className="grid gap-4 lg:grid-cols-2">{k.removed_kpis.map(removed)}</ul>}
              </div>
            ),
          }} />
      </ListPanel>
      <RubricViewDialog kpi={rubric} onClose={() => setRubric(null)} />
    </div>
  )
}
