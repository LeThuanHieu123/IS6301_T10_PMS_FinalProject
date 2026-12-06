import { useState } from 'react'
import { Download } from 'lucide-react'
import { useParams, useSearchParams } from 'react-router'
import DashboardSelect from '@/components/dashboard/DashboardSelect'
import ReportData from '@/components/dashboard/ReportData'
import NoticeBanner from '@/components/NoticeBanner'
import PageHeader from '@/components/PageHeader'
import { Button } from '@/components/ui/button'
import { errorText } from '@/data/api'
import { downloadReport, useDashboard, useDashboardReport, type ReportId, type ReportQuery } from '@/data/dashboard'

const textualFilters = ['org', 'department', 'l1', 'category', 'employee'] as const

function Report({ reportId }: { reportId: ReportId }) {
  const [params, setParams] = useSearchParams()
  const year = Number(params.get('year')) || undefined
  const compare_year = Number(params.get('compare_year')) || undefined
  const request: ReportQuery = { year, compare_year }
  for (const key of textualFilters) request[key] = params.get(key) ?? undefined
  const overview = useDashboard(year)
  const report = useDashboardReport(reportId, request)
  const [exporting, setExporting] = useState(false)
  const [exportError, setExportError] = useState<string>()
  const selectedYear = report.data?.year ?? overview.data?.year ?? year
  const years = overview.data?.years ?? []
  const yearOptions = years.map((year) => ({ value: String(year), label: String(year) }))
  const update = (key: string, value: string) => {
    const next = key === 'year' ? new URLSearchParams() : new URLSearchParams(params)
    if (value) next.set(key, value)
    else next.delete(key)
    setParams(next)
  }
  const exportExcel = async () => {
    if (!report.data) return
    setExporting(true)
    setExportError(undefined)
    try {
      await downloadReport(reportId, request, report.data.year)
    } catch (err) {
      setExportError(errorText(err))
    } finally {
      setExporting(false)
    }
  }
  return (
    <div className="min-w-0 space-y-6">
      <PageHeader title={report.data ? `${reportId} · ${report.data.title}` : reportId}
        back={`/dashboard${selectedYear ? `?year=${selectedYear}` : ''}`}
        actions={report.data && (
          <Button variant="outline" disabled={exporting} onClick={exportExcel}>
            <Download aria-hidden className="size-4" /> {exporting ? 'Đang xuất…' : 'Xuất Excel'}
          </Button>
        )} />
      {exportError && <NoticeBanner tone="danger" title={exportError} />}
      <div className="grid grid-cols-2 gap-3 rounded-xl border bg-card p-4 sm:grid-cols-3 lg:grid-cols-4">
        {years.length > 0 && <DashboardSelect label="Chu kỳ" selected={selectedYear?.toString()}
          options={yearOptions} onChange={(value) => update('year', value)} />}
        {reportId === 'D7' && years.length > 1 && (
          <DashboardSelect label="So sánh với chu kỳ" selected={compare_year?.toString()} empty="Chọn chu kỳ"
            options={yearOptions.filter((o) => o.value !== String(selectedYear))}
            onChange={(value) => update('compare_year', value)} />
        )}
        {report.data?.filters.map((filter) => (
          <DashboardSelect key={filter.key} label={filter.label} selected={request[filter.key] ?? undefined} empty="Tất cả"
            options={filter.options} onChange={(value) => update(filter.key, value)} />
        ))}
      </div>
      {report.isPending && <p role="status">Đang tải báo cáo…</p>}
      {report.isError && <NoticeBanner tone="danger" title={errorText(report.error)} />}
      {report.data?.tables.map((table) => <ReportData key={table.title} table={table} />)}
    </div>
  )
}

export default function DashboardReport() {
  const { reportId } = useParams()
  if (!reportId || !/^D([1-9]|10)$/.test(reportId)) {
    return <PageHeader title="Không tìm thấy báo cáo" back="/dashboard" />
  }
  return <Report key={reportId} reportId={reportId as ReportId} />
}
