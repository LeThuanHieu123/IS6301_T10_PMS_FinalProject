import ChartFrame from '@/components/dashboard/ChartFrame'
import { visualOf } from '@/components/dashboard/visuals'
import DataTable from '@/components/ds/DataTable'
import ListPanel from '@/components/ds/ListPanel'
import StatusBadge from '@/components/StatusBadge'
import type { DashboardTable } from '@/data/dashboard'
import { cellText } from '@/lib/dashboardData'
import { levelLabel, score4 } from '@/lib/norm'

type Props = {
  table: DashboardTable
  href?: string                 // "Mở báo cáo" (Overview)
  overview?: boolean            // Overview: leave the plain table out when the chart already prints every number
  hide?: string[]               // columns not shown (the Employee tab hides its own code, name and campus on every row)
}

// What an empty table means, where a bare 'no data' would read as a fault.
const EMPTY: Record<string, string> = {
  'Nhóm có nhân viên trễ hạn': 'Không có nhân viên trễ hạn.',
  'Chênh từ 2 mức trở lên': 'Không có nhân viên chênh từ 2 mức trở lên.',
  'Danh sách cần xử lý': 'Không có goal sheet cần xử lý.',
}
const WRAP = ['Ghi chú', 'Lý do', 'Nhân viên', 'Nhận xét', 'KPI', 'KRA', 'Trễ hạn']

/** One report table of menu 1: its chart (components/dashboard/visuals) and the numbers under it in the PMS table.
 *  Status and D9 stage cells are badges; scores show 4 digits with the 6 in the tooltip (ADR-09); empty cells "—". */
export default function ReportData({ table, href, overview, hide = [] }: Props) {
  const visual = visualOf(table, overview)
  const shown = table.columns.map((label, index) => ({ label, index })).filter((c) => !hide.includes(c.label))
  const rows = table.rows.map((values, index) => ({ values, index }))
  const columns = shown.map(({ label, index }) => ({
    key: String(index), header: label, width: WRAP.includes(label) ? undefined : '7rem', wrap: WRAP.includes(label),
    cell: (row: (typeof rows)[number]) => {
      const value = row.values[index] ?? null
      if ((label === 'Trạng thái' || (label === 'Giai đoạn' && table.title === 'Kết quả theo chu kỳ')) && typeof value === 'string') {
        return <StatusBadge status={value} />
      }
      if (label === 'Mức' && typeof value === 'string' && value.startsWith('NL-')) return levelLabel(value)
      if (label.startsWith('Điểm ') && value !== null && typeof value !== 'boolean') {
        return <span className="tabular-nums" title={String(value)}>{score4(String(value))}</span>
      }
      return <span className={typeof value === 'number' ? 'tabular-nums' : undefined}>{cellText(value)}</span>
    },
  }))
  const withTable = !(overview && visual?.complete)
  return (
    <ChartFrame title={table.title} href={href}
      description={rows.length ? undefined : EMPTY[table.title] ?? 'Chưa có dữ liệu trong phạm vi được xem.'}>
      {visual && rows.length > 0 && visual.node}
      {visual && !rows.length && table.title.startsWith('Cảnh báo lệch') && visual.node}
      {withTable && rows.length > 0 && (
        <ListPanel>
          <DataTable label={table.title} rows={rows} columns={columns} rowKey={(r) => String(r.index)} />
        </ListPanel>
      )}
    </ChartFrame>
  )
}
