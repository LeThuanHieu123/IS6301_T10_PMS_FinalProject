import BarList from '@/components/dashboard/BarList'
import ChartFrame from '@/components/dashboard/ChartFrame'
import ReportData from '@/components/dashboard/ReportData'
import TaskList from '@/components/dashboard/TaskList'
import TileRow from '@/components/dashboard/TileRow'
import StatusBadge from '@/components/StatusBadge'
import type { DashboardTab, DashboardTable } from '@/data/dashboard'
import { cellText, isPhase, isStep, num, pctText, reportPath } from '@/lib/dashboardData'

/** Order of the blocks under the numbers: the progress grid first, then late groups next to the flags, the bell curve
 *  with its warning, the self / L1 gap of the team, and the list of people last (it is the longest). */
const ORDER = ['Tiến độ theo nhóm (%)', 'Nhóm có nhân viên trễ hạn', 'Ngoại lệ đánh giá']
const HALF = new Set(['Nhóm có nhân viên trễ hạn', 'Ngoại lệ đánh giá'])
const LAST = 'Tiến độ từng nhân viên'

function reportOf(table: DashboardTable) {
  if (table.title.startsWith('Phân bố') || table.title.startsWith('Cảnh báo')) return 'D7'
  return table.title.startsWith('Chênh lệch') ? 'D5' : 'D1'
}

/** Work tab of Corporate HR, Campus HR and L1 (OV-CHR, OV-CAHR, OV-L1): the phase of each campus, the 8 steps of the
 *  cycle beside the to-do list, the counts of the role, then the charts; every block opens its D page (AC-d1). */
export default function OverviewTab({ tab, year }: { tab: DashboardTab; year: number }) {
  const open = new Set(tab.reports.map((r) => r.id))
  const href = (id: string | null | undefined) => (id && open.has(id as never) ? reportPath(id, year) : undefined)
  const phases = tab.metrics.filter(isPhase)
  const steps = tab.metrics.filter(isStep)
  const others = tab.metrics.filter((m) => !isPhase(m) && !isStep(m))
  const tables = tab.tables
  const block = (t: DashboardTable) => <ReportData key={t.title} table={t} overview href={href(reportOf(t))} />
  return (
    <div className="space-y-6">
      {phases.length > 0 && (
        <ul aria-label="Giai đoạn theo campus" className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-5">
          {phases.map((m) => (
            <li key={m.label} className="space-y-2 rounded-xl border bg-card p-4 shadow-xs">
              <div className="text-sm text-muted-foreground">{m.label}</div>
              <StatusBadge status={cellText(m.value)} />
              {m.note && <div className="text-xs text-muted-foreground">{m.note}</div>}
            </li>
          ))}
        </ul>
      )}
      <div className="grid gap-6 xl:grid-cols-3">
        {steps.length > 0 && (
          <ChartFrame title="Tiến độ chu kỳ" description="% nhân viên đã qua từng bước, trong phạm vi bạn được xem"
            href={href('D1')} className="xl:col-span-2">
            <BarList label="Tiến độ chu kỳ" max={100} items={steps.map((m) => {
              const value = num(typeof m.value === 'string' ? m.value.replace('%', '') : m.value)
              return { key: m.label, label: m.label, value, text: pctText(value), detail: m.note ?? undefined }
            })} />
          </ChartFrame>
        )}
        <TaskList tasks={tab.tasks} year={year} className={steps.length ? '' : 'xl:col-span-3'} />
      </div>
      <TileRow label="Số liệu theo vai trò" tiles={others.map((m) => ({
        label: m.label, value: cellText(m.value), hint: m.note ?? undefined, href: href(m.report),
      }))} />
      {tables.filter((t) => t.title === ORDER[0]).map(block)}
      <div className="grid items-start gap-6 xl:grid-cols-2">{tables.filter((t) => HALF.has(t.title)).map(block)}</div>
      {tables.filter((t) => !ORDER.includes(t.title) && t.title !== LAST).map(block)}
      {tables.filter((t) => t.title === LAST).map(block)}
    </div>
  )
}

