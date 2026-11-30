import { ClipboardPenLine, Eye, MessageSquare, TriangleAlert } from 'lucide-react'
import type { MidYear, MyKpi, MyKra, Side } from '@/data/midyear'
import { phaseOf } from '@/data/yearend'
import { FOCUS_RING } from '@/lib/focus'
import { num } from '@/lib/progress'
import { errorWord, hiddenShort } from '@/lib/review'
import { pct } from '@/lib/weights'
import CountBadge from '@/components/ds/CountBadge'
import DataTable, { type Column } from '@/components/ds/DataTable'
import RowActions from '@/components/ds/RowActions'
import LevelChip from '@/components/midyear/LevelChip'

export type OpenKpi = (code: string, tab: 'review' | 'comment') => void
type Props = { b: MidYear; kra: MyKra; editing: Side | null; errors: Record<string, string>; onOpen: OpenKpi }

/** The KPI of one KRA of the Mid-Year review (decision 0027 B5, CR-025 mục F.3; CR-026 mục G: no column Tiến độ, the bar is only in the drawer): # · KPI (name, code · weight in the KRA) ·
 *  Target · Achievement (Emp.) · Achievement (Manager) · Tự đánh giá · L1 đánh giá · Comment · Thao tác. The name, a
 *  double-click on the row and "Đánh giá" / "Xem chi tiết" in ⋮ open the drawer of the KPI; the Comment badge opens it on the
 *  tab Comment. A KPI the last Submit refused is tinted red with "Thiếu mức" / "Cần nhận xét". */
export default function KpiTable({ b, kra, editing, errors, onOpen }: Props) {
  const ach = (k: MyKpi, side: Side) => {
    const s = side === 'Employee' ? k.self : k.l1
    if (!s) return <span className="text-xs text-muted-foreground">{hiddenShort(b, side)}</span>
    return s.achievement === null ? <span className="text-muted-foreground">—</span> : <span className="tabular-nums">{num(s.achievement)}{k.unit ? ` ${k.unit}` : ''}</span>
  }
  const all: Column<MyKpi>[] = [
    { key: 'kpi', header: 'KPI', width: '14rem', wrap: true, cell: (k) => (
      <>
        <button type="button" onClick={() => onOpen(k.kpi_code, 'review')} className={`rounded-sm text-left font-medium hover:text-primary ${FOCUS_RING}`}>{k.kpi_name}</button>
        {errors[k.kpi_code] && <span role="alert" className="ml-2 inline-flex h-5 items-center gap-1 rounded-full bg-destructive/10 px-2 align-middle text-xs font-medium text-destructive">
          <TriangleAlert aria-hidden className="size-3" />{errorWord(errors[k.kpi_code])}</span>}
        <div className="mt-0.5 text-xs text-muted-foreground"><span className="font-mono">{k.kpi_code}</span> · {pct(k.weight_in_kra)} trong KRA</div>
      </>
    ) },
    { key: 'target', header: 'Target', width: '7rem', cell: (k) => <span className="tabular-nums">{num(k.target)}{k.unit ? ` ${k.unit}` : ''}</span> },
    { key: 'emp', header: 'Achievement (Emp.)', width: '9.5rem', cell: (k) => ach(k, 'Employee') },
    { key: 'mgr', header: 'Achievement (Manager)', width: '11rem', cell: (k) => ach(k, 'L1') },
    { key: 'self', header: 'Tự đánh giá', width: '7.5rem', align: 'center', cell: (k) => <LevelChip code={k.self?.level} /> },
    { key: 'l1', header: 'L1 đánh giá', width: '7.5rem', align: 'center', cell: (k) => <LevelChip code={k.l1?.level} /> },
    { key: 'talk', header: 'Comment', width: '6.5rem', align: 'center', cell: (k) => (k.comment_count > 0
      ? <button type="button" aria-label={`Mở comment của ${k.kpi_code}`} onClick={() => onOpen(k.kpi_code, 'comment')} className={`rounded-full ${FOCUS_RING}`}><CountBadge n={k.comment_count} /></button>
      : <span className="text-muted-foreground">—</span>) },
  ]
  const columns = all.filter((c) => c.key !== 'talk' || phaseOf(b) === 'MY')       // Year-End has no comments (BR-37.1)
  return (
    <DataTable<MyKpi> label={`KPI của KRA ${kra.kra_code}`} rows={kra.kpis} columns={columns} rowKey={(k) => k.kpi_code} paged={false}
      rowClass={(k) => (errors[k.kpi_code] ? 'bg-destructive/5 [&>td]:bg-destructive/5' : undefined)}
      onOpen={(k) => onOpen(k.kpi_code, 'review')}
      actions={(k) => (
        <RowActions label={k.kpi_code} actions={[
          editing
            ? { key: 'edit', label: 'Đánh giá', icon: ClipboardPenLine, onClick: () => onOpen(k.kpi_code, 'review') }
            : { key: 'view', label: 'Xem chi tiết', icon: Eye, onClick: () => onOpen(k.kpi_code, 'review') },
          ...(phaseOf(b) === 'MY' ? [{ key: 'comment', label: 'Comment', icon: MessageSquare, onClick: () => onOpen(k.kpi_code, 'comment') }] : []),
        ]} />
      )} />
  )
}
