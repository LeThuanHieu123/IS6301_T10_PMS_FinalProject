import { Link, useNavigate } from 'react-router'
import { TriangleAlert } from 'lucide-react'
import type { GoalRow } from '@/data/goals'
import { fmt } from '@/lib/format'
import { FOCUS_RING } from '@/lib/focus'
import DataTable, { type Column } from '@/components/ds/DataTable'
import RowActions, { type RowAction } from '@/components/ds/RowActions'
import { stampColumns } from '@/components/ds/Stamps'
import StatusBadge from '@/components/StatusBadge'
import { Checkbox } from '@/components/ui/checkbox'
import { TONE_CLASS } from '@/lib/status'

type Props = {
  rows: GoalRow[]; resetKey: unknown; onReassign: (r: GoalRow) => void; onExtend?: (r: GoalRow) => void
  picking: boolean; selected: Set<string>; onSelect: (ids: string[], on: boolean) => void
}

export const goalLink = (id: string) => `/goal-setting/${id}`
export const MINE = 'Của tôi'                  // relation of the reader's own goal sheet (DR-36)
export const canPick = (r: GoalRow) => !!r.goal_sheet_id && r.allowed_actions.includes('reassign')
const keyOf = (r: GoalRow) => r.goal_sheet_id ?? `${r.cycle_code}|${r.emp_code}`

const RESULT_TONE: Record<string, keyof typeof TONE_CLASS> = { 'Đã giao': 'success', 'Chưa giao': 'neutral', 'Không được giao': 'danger', 'Chưa có template': 'danger', 'Trùng template': 'warning' }

/** Kết quả giao as a small badge (docx 4.5: đã giao / chưa có template / trùng template; v19 chưa giao, không được giao
 *  after the Mid-Year close), the reason in its title. */
export function ResultBadge({ result, note }: { result: string; note?: string | null }) {
  return <span title={note ?? undefined} className={`inline-flex h-6 items-center rounded-full px-2.5 text-xs font-medium whitespace-nowrap ${TONE_CLASS[RESULT_TONE[result] ?? 'neutral']}`}>{result}</span>
}

/** The deadline of a row: date it was submitted, else the due date (red once passed; "Submit lại" after a re-apply). */
function Submitted({ r }: { r: GoalRow }) {
  if (r.submitted_at) return <span className="tabular-nums">{fmt(r.submitted_at)}</span>
  if (!r.due) return <span className="text-muted-foreground">—</span>
  return (
    <span className={`tabular-nums ${r.overdue ? 'font-medium text-destructive' : 'text-muted-foreground'}`}>
      {r.reapplied ? 'Submit lại' : 'Hạn'} {fmt(r.due)}{r.overdue && ' · quá hạn'}
    </span>
  )
}

/** "Của tôi" after the name: the reader's own goal sheet, always the first row (decision 0024 B5, instead of a column). */
function Mine() {
  return <span className="ml-2 inline-flex h-5 items-center rounded-full bg-primary/10 px-2 align-middle text-xs font-medium text-primary">Của tôi</span>
}

/** Menu 3 list (brief INC-05 screen 1, CR-016 column order; v19 decision 0022 B3: one row per employee of the cycle):
 *  ☐ (only when the reader has rows "trùng template" to give again) | # | Nhân viên (code · designation under it, "Của tôi" on
 *  the reader's own row) | Goal sheet ("—" while not given) | Campus | Template (bản lúc giao under it) | L1 | Kết quả giao |
 *  Nộp mục tiêu | Tạo | Cập nhật | Status | Thao tác ⋮ (Xem chi tiết, Giao lại template). The name column is just wide
 *  enough (14rem, may wrap); the frame scrolls sideways with ☐ / # + Nhân viên and Thao tác locked (decision 0024 B5). */
export default function GoalTable({ rows, resetKey, onReassign, onExtend, picking, selected, onSelect }: Props) {
  const navigate = useNavigate()
  const pickable = rows.filter(canPick).map((r) => r.goal_sheet_id!)
  const all = pickable.length > 0 && pickable.every((id) => selected.has(id))
  const some = pickable.some((id) => selected.has(id))
  const pick: Column<GoalRow>[] = !picking ? [] : [
    { key: 'pick', width: '2.75rem', align: 'center',
      header: <Checkbox aria-label="Chọn mọi dòng trùng template" disabled={!pickable.length} checked={all ? true : some ? 'indeterminate' : false}
        onCheckedChange={(v) => onSelect(pickable, v === true)} />,
      cell: (r) => canPick(r)
        ? <Checkbox aria-label={`Chọn ${r.full_name}`} checked={selected.has(r.goal_sheet_id!)} onCheckedChange={(v) => onSelect([r.goal_sheet_id!], v === true)} />
        : null },
  ]
  const columns: Column<GoalRow>[] = [
    ...pick,
    { key: 'name', header: 'Nhân viên', width: '14rem', wrap: true, cell: (r) => (
      <>
        {r.goal_sheet_id
          ? <Link to={goalLink(r.goal_sheet_id)} className={`rounded-sm font-medium text-foreground hover:text-primary ${FOCUS_RING}`}>{r.full_name}</Link>
          : <span className="font-medium">{r.full_name}</span>}
        {r.relation === MINE && <Mine />}
        <div className="mt-0.5 text-xs text-muted-foreground"><span className="font-mono">{r.emp_code}</span> · {r.designation}</div>
      </>
    ) },
    { key: 'gs', header: 'Goal sheet', width: '8.5rem', cell: (r) => r.goal_sheet_id
      ? <span className="font-mono text-sm">{r.goal_sheet_id}</span> : <span className="text-muted-foreground">—</span> },
    { key: 'org', header: 'Campus', width: '5rem', cell: (r) => r.org_code },
    { key: 'tpl', header: 'Template', width: '10rem', cell: (r) => r.template_code
      ? <><span className="font-mono text-sm">{r.template_code}</span>
          <div className="mt-0.5 text-xs text-muted-foreground">{r.source_version?.replace(`${r.template_code} `, '')}</div></>
      : r.candidates.length
        ? <span title="Trùng template: chọn một template để giao lại" className="inline-flex items-center gap-1 text-sm text-amber-800 dark:text-amber-300">
            <TriangleAlert aria-hidden className="size-3.5 shrink-0" />{r.candidates.join(', ')}</span>
      : <span className="text-muted-foreground">—</span> },
    { key: 'l1', header: 'L1', width: '9rem', cell: (r) => r.l1 ?? <span className="text-muted-foreground">—</span> },
    { key: 'result', header: 'Kết quả giao', width: '8.5rem', cell: (r) => <ResultBadge result={r.assign_result} note={r.exception_note} /> },
    { key: 'sub', header: 'Nộp mục tiêu', width: '9.5rem', cell: (r) => <Submitted r={r} /> },
    ...stampColumns<GoalRow>(),
    { key: 'status', header: 'Status', width: '8.5rem', cell: (r) => r.status
      ? <StatusBadge entity="Goal Sheet" status={r.status} /> : <span className="text-muted-foreground">—</span> },
  ]
  const actions = (r: GoalRow): RowAction[] => [
    ...(r.allowed_actions.includes('reassign') ? [{ key: 'reassign', label: 'Giao lại template', onClick: () => onReassign(r) }] : []),
    ...(onExtend && r.allowed_actions.includes('extend_ye_self')       // PM-23, INC-7a
      ? [{ key: 'extend', label: 'Gia hạn tự đánh giá', onClick: () => onExtend(r) }] : []),
  ]
  return (
    <DataTable label="Danh sách nhân viên và goal sheet" rows={rows} columns={columns} rowKey={keyOf} resetKey={resetKey} lock={picking ? 2 : 1}
      onOpen={(r) => r.goal_sheet_id && navigate(goalLink(r.goal_sheet_id))}
      actions={(r) => r.goal_sheet_id ? <RowActions label={r.goal_sheet_id} detail={goalLink(r.goal_sheet_id)} actions={actions(r)} /> : null} />
  )
}
