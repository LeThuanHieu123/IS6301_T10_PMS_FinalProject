import BarList from '@/components/dashboard/BarList'
import ChartFrame from '@/components/dashboard/ChartFrame'
import ReportData from '@/components/dashboard/ReportData'
import TaskList from '@/components/dashboard/TaskList'
import StatusBadge from '@/components/StatusBadge'
import type { DashboardTab } from '@/data/dashboard'
import { byTitle, cellText, isPhase, num, pick, reportPath } from '@/lib/dashboardData'

const PERSON = ['Mã nhân viên', 'Nhân viên', 'Campus']
const STATUS = new Set(['Trạng thái goal sheet'])

/** "Của tôi" tab (OV-EMP): where my goal sheet stands (phase, status, Year-End self rating, extension), what I must do, my
 *  KRA weights as bars, then my results from D9 (OV-EMP biểu đồ). Every row is mine, so the code / name / campus columns go. */
export default function EmployeeTab({ tab, year }: { tab: DashboardTab; year: number }) {
  const d9 = tab.reports.some((r) => r.id === 'D9') ? reportPath('D9', year) : undefined
  const kra = byTitle(tab.tables, 'KRA của tôi')
  const results = tab.tables.filter((t) => t !== kra)
  return (
    <div className="space-y-6">
      {tab.metrics.length > 0 && (
        <section aria-label="Goal sheet của tôi" className="rounded-xl border bg-card p-5 shadow-xs">
          <dl className="grid gap-x-6 gap-y-4 sm:grid-cols-2 xl:grid-cols-4">
            {tab.metrics.map((m) => (
              <div key={m.label} className="space-y-1.5">
                <dt className="text-sm text-muted-foreground">{m.label}</dt>
                <dd className="text-value font-semibold">
                  {isPhase(m) || STATUS.has(m.label) ? <StatusBadge status={cellText(m.value)} /> : cellText(m.value)}
                </dd>
                {m.note && <dd className="text-xs text-muted-foreground">{m.note}</dd>}
              </div>
            ))}
          </dl>
        </section>
      )}
      <div className="grid gap-6 xl:grid-cols-3">
        {kra && (
          <ChartFrame title="KRA và trọng số của tôi" description="Trọng số (%) trong goal sheet" className="xl:col-span-2">
            <BarList label="KRA và trọng số của tôi" max={100} items={kra.rows.map((r) => {
              const w = num(pick(kra, r, 'Trọng số (%)'))
              return { key: String(pick(kra, r, 'Mã KRA')), label: String(pick(kra, r, 'KRA')), sub: String(pick(kra, r, 'Mã KRA')),
                value: w, text: w === null ? '—' : `${cellText(w)}%` }
            })} />
          </ChartFrame>
        )}
        <TaskList tasks={tab.tasks} year={year} className={kra ? '' : 'xl:col-span-3'} />
      </div>
      {results.map((t) => <ReportData key={t.title} table={t} hide={PERSON} href={d9} />)}
    </div>
  )
}
