import { Link, useNavigate } from 'react-router'
import type { TemplateRow } from '@/data/templates'
import { fmt } from '@/lib/format'
import { FOCUS_RING } from '@/lib/focus'
import { withCycle } from '@/lib/useCycleParam'
import ChipList from '@/components/ds/ChipList'
import DataTable, { type Column } from '@/components/ds/DataTable'
import RowActions, { type RowAction } from '@/components/ds/RowActions'
import { stampColumns } from '@/components/ds/Stamps'
import StatusBadge from '@/components/StatusBadge'

type Props = { rows: TemplateRow[]; campusView: boolean; cycle?: string; resetKey: unknown; onEdit: (t: TemplateRow) => void; onDelete: (t: TemplateRow) => void }

/** 2.2 list laid out like the sample UI (CR-013 mục 3): # | template (code · version under it) | designations as chips |
 *  Cơ sở áp dụng as chips (CR-018) |
 *  publish date | Tạo | Cập nhật (CR-015 mục 3) | status badge | Thao tác ⋮ (CR-016 mục 2); KRA, KPI counts under the name. Status = the template status for Corporate HR, the status of his own
 *  campus for Campus HR (one status per row) in the chosen cycle, with its Global Version áp dụng in a column of its own
 *  (never inside the badge, decision 0022 A6). ⋮ holds Xem chi tiết and what allowed_actions gives (Sửa, Xóa). */
export default function TemplateTable({ rows, campusView, cycle, resetKey, onEdit, onDelete }: Props) {
  const navigate = useNavigate()
  const link = (t: TemplateRow) => withCycle(`/library/templates/${t.template_code}`, cycle)
  const columns: Column<TemplateRow>[] = [
    { key: 'name', header: 'Template', cell: (t) => (
      <>
        <Link to={link(t)} className={`rounded-sm font-medium text-foreground hover:text-primary ${FOCUS_RING}`}>{t.template_name}</Link>
        <div className="mt-0.5 text-xs text-muted-foreground"><span className="font-mono">{t.template_code}{t.version != null && ` · v${t.version}`}</span> · {t.kra_count} KRA · {t.kpi_count} KPI</div>
      </>
    ) },
    { key: 'des', header: 'Chức danh áp dụng', width: '9.5rem', cell: (t) => <ChipList items={t.designations} /> },
    { key: 'campus', header: 'Cơ sở áp dụng', width: '8.5rem', cell: (t) => <ChipList items={t.applicable_campus_codes} /> },
    { key: 'pub', header: 'Ngày publish', width: '7.5rem', cell: (t) => <span className="tabular-nums">{t.published_date ? fmt(t.published_date) : '—'}</span> },
    ...(campusView ? [{ key: 'base', header: 'Global Version áp dụng', width: '8rem',
      cell: (t: TemplateRow) => t.base_version != null ? <span className="font-mono text-sm">v{t.base_version}</span> : <span className="text-muted-foreground">—</span> }] : []),
    ...stampColumns<TemplateRow>(),
    { key: 'status', header: campusView ? 'Status campus' : 'Status', width: '8.5rem',
      cell: (t) => <StatusBadge entity={campusView ? 'Campus Template' : 'Template'} status={t.status} /> },
  ]
  const actions = (t: TemplateRow): RowAction[] => [
    ...(t.allowed_actions.includes('edit') ? [{ key: 'edit', label: 'Sửa', onClick: () => onEdit(t) }] : []),
    ...(t.allowed_actions.includes('delete') ? [{ key: 'delete', label: 'Xóa', tone: 'destructive' as const, onClick: () => onDelete(t) }] : []),
  ]
  return (
    <DataTable label="Danh sách template" rows={rows} columns={columns} rowKey={(t) => t.template_code} resetKey={resetKey} onOpen={(t) => navigate(link(t))}
      actions={(t) => <RowActions label={t.template_code} detail={link(t)} actions={actions(t)} />} />
  )
}
