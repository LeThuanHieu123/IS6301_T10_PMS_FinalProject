import { History } from 'lucide-react'
import { type RecordRow, useRecords } from '@/data/normalization'
import { fmtAt } from '@/lib/stamps'
import DataTable, { type Column } from '@/components/ds/DataTable'
import EmptyState from '@/components/ds/EmptyState'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import StatusBadge from '@/components/StatusBadge'
import { Skeleton } from '@/components/ui/skeleton'

const EVENT: Record<string, string> = { choose_level: 'Áp mức', redo: 'Áp lại', publish_pool: 'Publish' }

/** Tab "Lịch sử chuẩn hóa" (review G4.8 lượt 0 Q4): every round of the Normalization Records of the campus (the campus or
 *  one person), newest first, from the audit log. */
export default function HistoryTable({ cycleId }: { cycleId: number }) {
  const r = useRecords(cycleId)
  const cols: Column<RecordRow>[] = [
    { key: 'target', header: 'Phạm vi', cell: (x) => (x.scope_type === 'Pool' ? `Campus ${x.target}` : `${x.target_name} (${x.target})`) },
    { key: 'event', header: 'Thao tác', width: '7rem', cell: (x) => EVENT[x.event] ?? x.event },
    { key: 'round', header: 'Vòng', width: '5rem', align: 'center', cell: (x) => x.round_no ?? '—' },
    { key: 'level', header: 'Mức', width: '7rem', cell: (x) => <span className="font-mono text-xs">{x.level_code ?? '—'}</span> },
    { key: 'note', header: 'Lý do', wrap: true, width: '18rem', cell: (x) => (x.note ? x.note.replace(/^Vòng \d+ · \S+ /, '') : '—') },
    { key: 'by', header: 'Người làm', width: '10rem', cell: (x) => x.by },
    { key: 'at', header: 'Lúc', width: '9rem', cell: (x) => fmtAt(x.at) },
    { key: 'status', header: 'Status', width: '8rem', cell: (x) => (x.status ? <StatusBadge entity="Normalization Record" status={x.status} /> : '—') },
  ]
  return (
    <ListPanel>
      {r.isLoading && <PanelNote><Skeleton className="h-24 w-full" /></PanelNote>}
      {r.isSuccess && (r.data.length === 0
        ? <EmptyState bare icon={History} title="Chưa có lần chuẩn hóa nào" text="Áp mức cho campus hoặc cho một nhân viên ở tab Bảng chuẩn hóa." />
        : <DataTable label="Lịch sử chuẩn hóa" rows={r.data} columns={cols} rowKey={(x) => `${x.at}|${x.target}|${x.event}`} />)}
    </ListPanel>
  )
}
