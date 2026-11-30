import { Link, useNavigate } from 'react-router'
import type { CycleRow } from '@/data/cycles'
import { fmt } from '@/lib/format'
import { FOCUS_RING } from '@/lib/focus'
import DataTable, { type Column } from '@/components/ds/DataTable'
import RowActions, { type RowAction } from '@/components/ds/RowActions'
import { stampColumns } from '@/components/ds/Stamps'
import StatusBadge from '@/components/StatusBadge'

type Props = { rows: CycleRow[]; resetKey: unknown; onClone: (c: CycleRow) => void; onActivate: (c: CycleRow) => void }

/** 8.2 list (CR-013 table): one row per campus cycle; Tạo, Cập nhật (CR-015 mục 3), Status, then "Thao tác" with ⋮
 *  (Xem chi tiết, Kích hoạt, Clone from allowed_actions; CR-016 mục 2). */
export default function CycleTable({ rows, resetKey, onClone, onActivate }: Props) {
  const navigate = useNavigate()
  const columns: Column<CycleRow>[] = [
    { key: 'name', header: 'Chu kỳ', cell: (c) => (
      <>
        <Link to={`/config/cycle/${c.id}`} className={`rounded-sm font-medium text-foreground hover:text-primary ${FOCUS_RING}`}>{c.cycle_name}</Link>
        <div className="mt-0.5 text-xs text-muted-foreground"><span className="font-mono">{c.cycle_code}</span> · <span title={c.org_name}>{c.org_code}</span></div>
      </>
    ) },
    { key: 'dates', header: 'Thời gian', width: '11rem', cell: (c) => <span className="tabular-nums">{fmt(c.start_date)} – {fmt(c.end_date)}</span> },
    { key: 'policy', header: 'Policy đã chốt', width: '8rem', cell: (c) => (c.policy_code ? <span className="font-mono text-sm">{c.policy_code}</span> : <span className="text-muted-foreground">Chưa chốt</span>) },
    ...stampColumns<CycleRow>(),
    { key: 'status', header: 'Status', width: '9rem', cell: (c) => <StatusBadge entity="Appraisal Cycle" status={c.status} /> },
  ]
  const actions = (c: CycleRow): RowAction[] => [
    ...(c.allowed_actions.includes('activate') ? [{ key: 'activate', label: 'Kích hoạt', onClick: () => onActivate(c) }] : []),
    ...(c.allowed_actions.includes('clone') ? [{ key: 'clone', label: 'Clone', onClick: () => onClone(c) }] : []),
  ]
  return (
    <DataTable label="Danh sách chu kỳ" rows={rows} columns={columns} rowKey={(c) => String(c.id)} resetKey={resetKey} onOpen={(c) => navigate(`/config/cycle/${c.id}`)}
      actions={(c) => <RowActions label={`${c.cycle_code} ${c.org_code}`} detail={`/config/cycle/${c.id}`} actions={actions(c)} />} />
  )
}
