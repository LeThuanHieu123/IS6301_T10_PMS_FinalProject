import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router'
import { ListPlus, SearchX } from 'lucide-react'
import type { KpiLine, KraLine, Template } from '@/data/templates'
import { useKpiStatus } from '@/data/useKpiStatus'
import { fold } from '@/lib/format'
import { FOCUS_RING } from '@/lib/focus'
import { pct } from '@/lib/weights'
import DataTable, { type Column } from '@/components/ds/DataTable'
import EmptyState from '@/components/ds/EmptyState'
import FilterBar from '@/components/ds/FilterBar'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import RowActions from '@/components/ds/RowActions'
import SearchBox from '@/components/ds/SearchBox'
import StatCard from '@/components/ds/StatCard'
import AddKpiDialog from '@/components/template/AddKpiDialog'
import RubricViewDialog from '@/components/template/RubricViewDialog'
import TemplateKpiCards, { WeightPill } from '@/components/template/TemplateKpiCards'
import CampusMark from '@/components/campus/CampusMark'
import { Button } from '@/components/ui/button'

type Row = KraLine & { shown: KpiLine[] }

/** Tab "KRA & KPI" of a template (CR-015 mục 6, like the sample UI and like 2.1): two number cards (Số KRA; Số KPI and
 *  the KRA total, red while it is not 100%, DR-03), a search, the KRA table (code, name, number of KPI, KRA weight as a
 *  pill); opening a KRA shows its KPI as cards with "Xem" rubric, and the KPI total of that KRA (red when not 100%,
 *  except a KRA at 0%, BR-02.4). "Thêm KRA & KPI" (Corporate HR, Draft / Revoked: same right as Sửa) opens the big
 *  popup that adds KPI of the library straight away (CR-015 mục 7). */
export default function TemplateLines({ t }: { t: Template }) {
  const navigate = useNavigate()
  const setStatus = useKpiStatus()
  const [q, setQ] = useState('')
  const [opened, setOpened] = useState<Set<string>>(new Set())
  const [rubric, setRubric] = useState<KpiLine | null>(null)
  const [adding, setAdding] = useState(false)
  const canAdd = t.allowed_actions.includes('edit')
  const org = t.campus?.org_code
  const kpiCount = t.kras.reduce((n, k) => n + k.kpis.length, 0)
  const short = t.kra_total !== 100
  const rows: Row[] = useMemo(() => {
    const s = fold(q.trim())
    return t.kras.flatMap((k) => {
      const kraHit = !s || fold(`${k.kra_code} ${k.kra_name}`).includes(s)
      const shown = kraHit ? k.kpis : k.kpis.filter((p) => fold(`${p.kpi_code} ${p.kpi_name}`).includes(s))
      return kraHit || shown.length ? [{ ...k, shown }] : []
    })
  }, [t.kras, q])
  const openKey = q.trim() ? rows.map((r) => r.kra_code).join() : t.kras[0]?.kra_code ?? ''
  useEffect(() => setOpened(new Set(q.trim() ? rows.map((r) => r.kra_code) : t.kras[0] ? [t.kras[0].kra_code] : [])), [openKey]) // eslint-disable-line react-hooks/exhaustive-deps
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
        <Link to={`/library/kra/${r.kra_code}`} className={`rounded-sm font-medium text-foreground hover:text-primary ${FOCUS_RING}`}>{r.kra_name}</Link>
        <CampusMark org={org} own={r.campus_part} changed={r.changed} />
      </span>
    ) },
    { key: 'kpis', header: 'Số KPI', width: '6rem', align: 'center', cell: (r) => <span className="tabular-nums">{r.kpis.length}</span> },
    { key: 'weight', header: 'Trọng số KRA', width: '8.5rem', align: 'center', cell: (r) => <WeightPill value={r.kra_weight} /> },
  ]
  const kpiTotal = (r: Row) => {
    const bad = r.kra_weight > 0 && r.kpi_total !== 100
    return (
      <p className={`mb-3 text-sm ${bad ? 'font-semibold text-destructive' : 'text-muted-foreground'}`}>
        {r.kra_weight === 0 ? 'KRA 0%: không kiểm tổng KPI, không giao xuống goal sheet (BR-02.4)' : `Tổng trọng số KPI trong KRA: ${pct(r.kpi_total)}${bad ? ' (cần 100%)' : ''}`}
      </p>
    )
  }
  const add = canAdd && <Button variant="outline" onClick={() => setAdding(true)}><ListPlus className="size-4" />Thêm KRA &amp; KPI</Button>
  return (
    <div className="space-y-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <StatCard label="Số KRA" value={t.kras.length} hint={org ? `Bản đang dùng của ${org}: ${t.campus?.current}` : t.shown_version ? `Bản đã publish v${t.shown_version}` : 'Bản gốc đang xem'} />
        <StatCard label="Số KPI (tổng trọng số KRA)" value={<span className={short ? 'text-destructive' : ''}>{kpiCount} ({pct(t.kra_total)})</span>}
          hint={short ? <span className="font-medium text-destructive">Tổng trọng số KRA cần 100% để Publish</span> : `Tổng trọng số hiệu lực ${pct(t.effective_total)}`} />
      </div>
      <ListPanel toolbar={<FilterBar search={<SearchBox value={q} onChange={setQ} label="Tìm KRA hoặc KPI của template" placeholder="Tìm mã hoặc tên KRA, KPI…" />} aside={add} />}>
        {t.kras.length === 0
          ? <EmptyState bare icon={ListPlus} title="Template chưa có KRA nào" text={canAdd ? 'Bấm "Thêm KRA & KPI" để chọn KPI từ library.' : 'Corporate HR thêm KRA - KPI khi template ở Draft hoặc Revoked.'} />
          : rows.length === 0
            ? <PanelNote><EmptyState bare icon={SearchX} title="Không có KRA hoặc KPI nào khớp" text="Thử đổi từ khóa tìm." /></PanelNote>
            : <DataTable label="KRA của template" rows={rows} columns={columns} rowKey={(r) => r.kra_code} paged={false} resetKey={openKey} lock={2}
                onOpen={(r) => navigate(`/library/kra/${r.kra_code}`)}
                actions={(r) => <RowActions label={r.kra_code} detail={`/library/kra/${r.kra_code}`} actions={[]} />}
                expand={{
                  isOpen: (r) => opened.has(r.kra_code), toggle, label: (r) => r.kra_name,
                  render: (r) => <>{kpiTotal(r)}<TemplateKpiCards kpis={r.shown} org={org} onRubric={setRubric} onActivate={(k) => setStatus(k.kpi_code, 'activate')} /></>,
                }} />}
      </ListPanel>
      <RubricViewDialog kpi={rubric} onClose={() => setRubric(null)} />
      {canAdd && <AddKpiDialog t={t} open={adding} onClose={() => setAdding(false)} />}
    </div>
  )
}
