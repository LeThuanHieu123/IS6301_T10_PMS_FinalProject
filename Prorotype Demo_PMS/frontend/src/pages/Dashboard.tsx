import { ArrowUpRight, ChevronRight } from 'lucide-react'
import { Link, useNavigate, useSearchParams } from 'react-router'
import CountBadge from '@/components/ds/CountBadge'
import StatCard from '@/components/ds/StatCard'
import DashboardSelect from '@/components/dashboard/DashboardSelect'
import ReportData, { cellText } from '@/components/dashboard/ReportData'
import NoticeBanner from '@/components/NoticeBanner'
import PageHeader from '@/components/PageHeader'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { errorText } from '@/data/api'
import { useDashboard, type DashboardTab } from '@/data/dashboard'
import { FOCUS_RING } from '@/lib/focus'

function reportPath(id: string, year: number) {
  return `/dashboard/reports/${id}?year=${year}`
}

function OverviewTab({ tab, year }: { tab: DashboardTab; year: number }) {
  const navigate = useNavigate()
  const available = new Set(tab.reports.map((report) => report.id))
  return (
    <div className="space-y-6">
      {tab.metrics.length > 0 && (
        <section className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-4" aria-label="Thẻ số liệu">
          {tab.metrics.map((metric) => (
            <StatCard key={metric.label} label={metric.label}
              value={cellText(metric.value)}
              hint={metric.note}
              onClick={metric.report && available.has(metric.report) ? () => navigate(reportPath(metric.report!, year)) : undefined} />
          ))}
        </section>
      )}
      {tab.tasks.length > 0 && (
        <section className="rounded-xl border bg-card p-5 shadow-xs">
          <h2 className="mb-2 text-base font-semibold">Việc cần làm</h2>
          <ul className="divide-y">
            {tab.tasks.map((item) => (
              <li key={item.label}>
                <Link to={item.path.startsWith('/dashboard') ? `${item.path}?year=${year}` : item.path}
                  className={`flex items-center gap-3 rounded-md py-3 text-sm hover:text-primary ${FOCUS_RING}`}>
                  <span className="flex-1">{item.label}</span>
                  <CountBadge n={item.count} />
                  <ChevronRight aria-hidden className="size-4 text-muted-foreground" />
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}
      {tab.tables.map((table) => {
        const id = table.title.startsWith('Phân bố') || table.title.startsWith('Cảnh báo') ? 'D7'
          : table.title.startsWith('Chênh lệch') ? 'D5' : tab.role === 'EMP' ? 'D9' : 'D1'
        return <ReportData key={table.title} table={table} href={available.has(id) ? reportPath(id, year) : undefined} />
      })}
    </div>
  )
}

export default function Dashboard() {
  const [params, setParams] = useSearchParams()
  const query = useDashboard(Number(params.get('year')) || undefined)
  const data = query.data
  return (
    <div className="min-w-0 space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <PageHeader title="Overview" />
        {!!data?.years.length && (
          <DashboardSelect label="Chu kỳ" selected={String(data.year)}
            options={data.years.map((year) => ({ value: String(year), label: String(year) }))}
            onChange={(year) => setParams({ year })} />
        )}
      </div>
      {query.isPending && <p role="status">Đang tải dashboard…</p>}
      {query.isError && <NoticeBanner tone="danger" title={errorText(query.error)} />}
      {data && (
        <>
          {data.tabs.length > 1 ? (
            <Tabs defaultValue={data.tabs[0].role} className="min-w-0 gap-4">
              <TabsList>{data.tabs.map((tab) => <TabsTrigger key={tab.role} value={tab.role}>{tab.label}</TabsTrigger>)}</TabsList>
              {data.tabs.map((tab) => (
                <TabsContent className="min-w-0" key={tab.role} value={tab.role}><OverviewTab tab={tab} year={data.year} /></TabsContent>
              ))}
            </Tabs>
          ) : data.tabs[0] && <OverviewTab tab={data.tabs[0]} year={data.year} />}
          {!!data.reports.length && (
            <section className="space-y-3">
              <h2 className="text-base font-semibold">Tất cả báo cáo</h2>
              <div className="grid gap-2 md:grid-cols-2 xl:grid-cols-3">
                {data.reports.map((report) => (
                  <Link key={report.id} to={reportPath(report.id, data.year)}
                    className={`flex justify-between gap-3 rounded-lg border bg-card p-3 text-sm hover:border-primary/40 ${FOCUS_RING}`}>
                    <span>{report.id} · {report.title}</span><ArrowUpRight aria-hidden className="size-4 shrink-0" />
                  </Link>
                ))}
              </div>
            </section>
          )}
        </>
      )}
    </div>
  )
}
