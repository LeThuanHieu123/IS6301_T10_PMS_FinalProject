import { useState } from 'react'
import { Download } from 'lucide-react'
import { useParams, useSearchParams } from 'react-router'
import ReportData from '@/components/dashboard/ReportData'
import FilterBar from '@/components/ds/FilterBar'
import HeaderSelect from '@/components/ds/HeaderSelect'
import NoticeBanner from '@/components/NoticeBanner'
import PageHeader from '@/components/PageHeader'
import { Button } from '@/components/ui/button'
import { errorText } from '@/data/api'
import { downloadReport, useDashboard, useDashboardReport, type ReportId, type ReportQuery } from '@/data/dashboard'

const textualFilters = ['org', 'department', 'l1', 'category', 'employee'] as const

/** One D page (AC-d8): cycle (and for D7 the cycle to compare with) at the top right, the dimension filters in the one
 *  "Bộ lọc" pattern of PMS with a chip per active filter, "Xuất Excel" with the same filters, then the tables with their
 *  charts. The filters and the numbers come from the backend; the page keeps them in the address so a link opens the same view. */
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
  const years = (overview.data?.years ?? []).map((y) => ({ code: String(y), name: `Chu kỳ ${y}` }))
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
  const fields = (report.data?.filters ?? []).map((f) => ({
    key: f.key, label: f.label, value: request[f.key] ?? '',
    options: [{ value: '', label: 'Tất cả' }, ...f.options], onChange: (v: string) => update(f.key, v),
  }))
  return (
    <div className="min-w-0 space-y-6">
      <PageHeader title={report.data ? `${reportId} · ${report.data.title}` : reportId}
        back={`/dashboard${selectedYear ? `?year=${selectedYear}` : ''}`}
        description={report.data && `Chu kỳ ${report.data.year}${compare_year ? `, so sánh với ${compare_year}` : ''}. Excel xuất đúng bộ lọc đang chọn.`}
        actions={<>
          <HeaderSelect label="Chu kỳ" options={years} value={selectedYear ? String(selectedYear) : ''} onChange={(v) => update('year', v)} />
          {reportId === 'D7' && years.length > 1 && (
            <HeaderSelect label="So sánh với chu kỳ" all="Không so sánh" value={compare_year ? String(compare_year) : ''}
              options={years.filter((o) => o.code !== String(selectedYear)).map((o) => ({ ...o, name: `So sánh ${o.code}` }))}
              onChange={(v) => update('compare_year', v)} />
          )}
          {report.data && (
            <Button variant="outline" disabled={exporting} onClick={exportExcel}>
              <Download aria-hidden className="size-4" /> {exporting ? 'Đang xuất…' : 'Xuất Excel'}
            </Button>
          )}
        </>} />
      {fields.length > 0 && <FilterBar fields={fields} />}
      {exportError && <NoticeBanner tone="danger" title={exportError} />}
      {report.isPending && <p role="status" className="text-sm text-muted-foreground">Đang tải báo cáo…</p>}
      {report.isError && <NoticeBanner tone="danger" title={errorText(report.error)} />}
      <div className={`space-y-6 transition-opacity ${report.isFetching && report.data ? 'opacity-60' : ''}`}>
        {report.data?.tables.map((table) => <ReportData key={table.title} table={table} />)}
      </div>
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
