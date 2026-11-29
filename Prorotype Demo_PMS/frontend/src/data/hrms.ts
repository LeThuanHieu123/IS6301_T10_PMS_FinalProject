// Demo tools, HRMS mock (only in demo mode): change sets of TS-33, change form, change log.
import { useQuery } from '@tanstack/react-query'
import { api } from '@/data/api'

export const useChangesets = () => useQuery({ queryKey: ['hrms-changesets'], queryFn: async () => (await api.GET('/api/demo/hrms/changesets')).data ?? [] })

export const useHrmsLog = () => useQuery({ queryKey: ['hrms-log'], queryFn: async () => (await api.GET('/api/demo/hrms/log')).data ?? [] })

export const runChangeset = (set_id: string) => api.POST('/api/demo/hrms/changesets/{set_id}', { params: { path: { set_id } } })

export const employeeChange = (emp_code: string, status: 'Active' | 'Inactive' | null, reports_to: string | null) =>
  api.POST('/api/demo/hrms/employee-change', { body: { emp_code, status, reports_to } })
