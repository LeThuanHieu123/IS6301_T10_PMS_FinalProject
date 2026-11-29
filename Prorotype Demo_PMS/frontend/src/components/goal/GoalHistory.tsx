import { errorText } from '@/data/api'
import { type GoalHistoryRow, useGoalHistory } from '@/data/goals'
import { History } from 'lucide-react'
import { fmtAt } from '@/lib/stamps'
import DataTable, { type Column } from '@/components/ds/DataTable'
import EmptyState from '@/components/ds/EmptyState'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import StatusBadge from '@/components/StatusBadge'
import { Skeleton } from '@/components/ui/skeleton'

/** Tab History of a goal sheet: every status change (audit log, BR-29.3) with who did it and why: given by the system
 *  (Apply of the Campus HR, a new person), giao lại thủ công, Submit, áp lại theo bản mới (BR-39.4). */
export default function GoalHistory({ id }: { id: string }) {
  const q = useGoalHistory(id)
  const columns: Column<GoalHistoryRow>[] = [
    { key: 'at', header: 'Thời gian', width: '9.5rem', cell: (r) => <span className="tabular-nums">{fmtAt(r.at)}</span> },
    { key: 'event', header: 'Thao tác', cell: (r) => (
      <><div className="font-medium">{r.event}</div>{r.reason && <div className="mt-0.5 text-xs whitespace-normal text-muted-foreground">{r.reason}</div>}</>
    ) },
    { key: 'by', header: 'Người làm', width: '10rem', cell: (r) => r.by },
    { key: 'from', header: 'Từ', width: '9rem', cell: (r) => r.from_status ? <StatusBadge entity="Goal Sheet" status={r.from_status} /> : <span className="text-muted-foreground">—</span> },
    { key: 'to', header: 'Thành', width: '9rem', cell: (r) => r.to_status ? <StatusBadge entity="Goal Sheet" status={r.to_status} /> : <span className="text-muted-foreground">—</span> },
  ]
  return (
    <ListPanel>
      {q.isLoading && <PanelNote><Skeleton className="h-24 w-full" /></PanelNote>}
      {q.isError && <PanelNote><p className="text-sm text-destructive">Không tải được History: {errorText(q.error)}</p></PanelNote>}
      {q.data && (q.data.length === 0
        ? <EmptyState bare icon={History} title="Chưa có thay đổi nào" text="Mỗi lần giao, Submit, áp lại ghi một dòng ở đây." />
        : <DataTable label="History của goal sheet" rows={q.data} columns={columns} rowKey={(r) => `${r.at}|${r.event}|${r.to_status}`} paged={false} />)}
    </ListPanel>
  )
}
