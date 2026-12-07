import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { api, unwrap } from '@/data/api'
import type { components, paths } from '@/data/schema'

type Schemas = components['schemas']
export type DashboardTable = Schemas['DashboardTable']
export type DashboardTab = Schemas['DashboardTab']
export type DashboardMetric = Schemas['DashboardMetric']
export type ReportId = Schemas['ReportLink']['id']
export type ReportQuery = NonNullable<paths['/api/dashboard/reports/{report_id}']['get']['parameters']['query']>

export function useDashboard(year?: number) {
  return useQuery({
    queryKey: ['dashboard', year],
    queryFn: () => unwrap(api.GET('/api/dashboard/overview', { params: { query: { year } } })),
    retry: false,
  })
}

export function useDashboardReport(report_id: ReportId, query: ReportQuery) {
  return useQuery({
    queryKey: ['dashboard-report', report_id, query],
    queryFn: () => unwrap(api.GET('/api/dashboard/reports/{report_id}', { params: { path: { report_id }, query } })),
    retry: false,
    placeholderData: keepPreviousData,      // a new filter keeps the charts on screen (faded) until the numbers arrive
  })
}

export async function downloadReport(report_id: ReportId, query: ReportQuery, year: number) {
  const { data, error, response } = await api.GET('/api/dashboard/reports/{report_id}/export', {
    params: { path: { report_id }, query },
    parseAs: 'blob',
  })
  if (!response.ok || !data) throw error ?? new Error('Không tải được báo cáo Excel')
  const href = URL.createObjectURL(data)
  const link = document.createElement('a')
  link.href = href
  link.download = `${report_id}-${year}.xlsx`
  link.click()
  setTimeout(() => URL.revokeObjectURL(href), 1000)
}
