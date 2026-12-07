import { ArrowUpRight } from 'lucide-react'
import { Link, useSearchParams } from 'react-router'
import ChartFrame from '@/components/dashboard/ChartFrame'
import EmployeeTab from '@/components/dashboard/EmployeeTab'
import OverviewTab from '@/components/dashboard/OverviewTab'
import HeaderSelect from '@/components/ds/HeaderSelect'
import NoticeBanner from '@/components/NoticeBanner'
import PageHeader from '@/components/PageHeader'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { errorText } from '@/data/api'
import { useDashboard, type DashboardTab } from '@/data/dashboard'
import { reportPath } from '@/lib/dashboardData'
import { FOCUS_RING } from '@/lib/focus'

function TabBody({ tab, year }: { tab: DashboardTab; year: number }) {
  return tab.role === 'EMP' ? <EmployeeTab tab={tab} year={year} /> : <OverviewTab tab={tab} year={year} />
}

/** Menu 1 · Overview (INC-9, AC-d1): the cycle chooser at the top right like every list, one tab per role (work tab and
 *  "Của tôi" for people with both, DR-36), and the reports the viewer may open at the end. */
export default function Dashboard() {
  const [params, setParams] = useSearchParams()
  const query = useDashboard(Number(params.get('year')) || undefined)
  const data = query.data
  return (
    <div className="min-w-0 space-y-6">
      <PageHeader title="Overview"
        description={data && `Số liệu chu kỳ ${data.year}, trong phạm vi dữ liệu bạn được xem.`}
        actions={!!data?.years.length && (
          <HeaderSelect label="Chu kỳ" value={String(data.year)} onChange={(year) => setParams({ year })}
            options={data.years.map((y) => ({ code: String(y), name: `Chu kỳ ${y}` }))} />
        )} />
      {query.isPending && <p role="status" className="text-sm text-muted-foreground">Đang tải dashboard…</p>}
      {query.isError && <NoticeBanner tone="danger" title={errorText(query.error)} />}
      {data && (
        <>
          {data.tabs.length > 1 ? (
            <Tabs defaultValue={data.tabs[0].role} className="min-w-0 gap-6">
              <TabsList>{data.tabs.map((tab) => <TabsTrigger key={tab.role} value={tab.role}>{tab.label}</TabsTrigger>)}</TabsList>
              {data.tabs.map((tab) => (
                <TabsContent className="min-w-0" key={tab.role} value={tab.role}><TabBody tab={tab} year={data.year} /></TabsContent>
              ))}
            </Tabs>
          ) : data.tabs[0] && <TabBody tab={data.tabs[0]} year={data.year} />}
          {!!data.reports.length && (
            <ChartFrame title="Tất cả báo cáo" description="Mỗi báo cáo có bộ lọc riêng và xuất Excel theo đúng phạm vi bạn được xem.">
              <ul className="grid gap-2 md:grid-cols-2 xl:grid-cols-3">
                {data.reports.map((report) => (
                  <li key={report.id}>
                    <Link to={reportPath(report.id, data.year)}
                      className={`flex items-center justify-between gap-3 rounded-lg border px-4 py-3 text-sm transition-colors hover:border-primary/40 hover:bg-accent/40 ${FOCUS_RING}`}>
                      <span><span className="font-semibold text-tertiary">{report.id}</span> · {report.title}</span>
                      <ArrowUpRight aria-hidden className="size-4 shrink-0 text-muted-foreground" />
                    </Link>
                  </li>
                ))}
              </ul>
            </ChartFrame>
          )}
        </>
      )}
    </div>
  )
}
