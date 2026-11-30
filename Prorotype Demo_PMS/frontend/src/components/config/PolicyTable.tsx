import { Link, useNavigate } from 'react-router'
import { FOCUS_RING } from '@/lib/focus'
import type { PolicyRow } from '@/data/policies'
import ChipList from '@/components/ds/ChipList'
import DataTable, { type Column } from '@/components/ds/DataTable'
import RowActions, { type RowAction } from '@/components/ds/RowActions'
import { stampColumns } from '@/components/ds/Stamps'
import PolicySwitch from '@/components/config/PolicySwitch'
import StatusBadge from '@/components/StatusBadge'

type Props = { rows: PolicyRow[]; resetKey: unknown; onClone: (code: string) => void; onDelete: (p: PolicyRow) => void }

/** 8.1 list (CR-013 table): policy (code · version · year under it, CR-015), campuses as chips, Self : L1, Tạo, Cập nhật
 *  (CR-015 mục 3), status badge, then "Thao tác" (CR-016 mục 1): the Bật / Tắt switch for Corporate HR (off with its
 *  reason when a rule blocks it, BR-35.3, BR-35.8) and ⋮ with Xem chi tiết, Clone, Xóa from allowed_actions.
 *  History is on the detail page. */
export default function PolicyTable({ rows, resetKey, onClone, onDelete }: Props) {
  const navigate = useNavigate()
  const canToggle = (p: PolicyRow) => [...p.allowed_actions, ...Object.keys(p.blocked)].some((a) => a.startsWith('toggle'))
  const columns: Column<PolicyRow>[] = [
    { key: 'name', header: 'Policy', cell: (p) => (
      <>
        <Link to={`/config/policy/${encodeURIComponent(p.policy_code)}`} className={`rounded-sm font-medium text-foreground hover:text-primary ${FOCUS_RING}`}>{p.policy_name}</Link>
        <div className="mt-0.5 text-xs text-muted-foreground"><span className="font-mono">{p.policy_code} · v{p.version}</span> · năm {p.appraisal_year}</div>
      </>
    ) },
    { key: 'campuses', header: 'Campus áp dụng', width: '9rem', cell: (p) => <ChipList items={p.campuses} max={2} /> },
    { key: 'weights', header: 'Self : L1', width: '6rem', align: 'center', cell: (p) => <span className="tabular-nums">{p.self_weight} : {p.l1_weight}</span> },
    ...stampColumns<PolicyRow>(),
    { key: 'status', header: 'Status', width: '7.5rem', cell: (p) => <StatusBadge entity="Appraisal Policy" status={p.status} /> },
  ]
  const actions = (p: PolicyRow): RowAction[] => [
    ...(p.allowed_actions.includes('clone') ? [{ key: 'clone', label: 'Clone', onClick: () => onClone(p.policy_code) }] : []),
    ...(p.allowed_actions.includes('delete') ? [{ key: 'delete', label: 'Xóa', tone: 'destructive' as const, onClick: () => onDelete(p) }] : []),
  ]
  return (
    <DataTable label="Danh sách policy" rows={rows} columns={columns} rowKey={(p) => p.policy_code} resetKey={resetKey} onOpen={(p) => navigate(`/config/policy/${encodeURIComponent(p.policy_code)}`)}
      actions={(p) => (
        <div className="flex items-center justify-center gap-2">
          {canToggle(p) && <PolicySwitch policy={p} bare />}
          <RowActions label={p.policy_code} detail={`/config/policy/${encodeURIComponent(p.policy_code)}`} actions={actions(p)} />
        </div>
      )} />
  )
}
