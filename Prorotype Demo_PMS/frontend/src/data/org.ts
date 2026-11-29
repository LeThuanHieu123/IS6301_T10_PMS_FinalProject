// Menu 7.1 / 7.2: loading organization data (HRMS, read only) and the one write of 7.1 (PMS eligible flag, PM-40).
import { useQuery } from '@tanstack/react-query'
import { api, unwrap } from '@/data/api'
import type { components } from '@/data/schema'

type S = components['schemas']
export type Unit = S['UnitOut']
export type ChartNode = S['ChartNode']
export type Chart = S['ChartOut']
export type Panel = S['PanelOut']
export type DirectoryRow = S['DirectoryRow']
export type Designation = S['DesignationOut']
export type DirectoryFilter = { org?: string; dept?: string; designation?: string; category?: string; status?: 'Active' | 'Inactive' | 'all'; has_account?: boolean }

export const useOverview = () => useQuery({ queryKey: ['org-units'], queryFn: () => unwrap(api.GET('/api/org-units')) })

export const useOrgChart = (org: string, dept: string | null) => useQuery({
  queryKey: ['org-chart', org, dept],
  queryFn: () => unwrap(api.GET('/api/org-chart', { params: { query: { org, dept } } })),
})

export const usePanel = (code: string | null) => useQuery({
  queryKey: ['employee', code],
  enabled: !!code,
  queryFn: () => unwrap(api.GET('/api/employees/{code}', { params: { path: { code: code! } } })),
})

export const useDirectory = (f: DirectoryFilter) => useQuery({
  queryKey: ['employees', f],
  queryFn: () => unwrap(api.GET('/api/employees', { params: { query: f } })),
})

export const useDesignations = () => useQuery({ queryKey: ['designations'], retry: false, queryFn: () => unwrap(api.GET('/api/designations')) })

export const useDepartments = () => useQuery({ queryKey: ['departments'], retry: false, queryFn: () => unwrap(api.GET('/api/departments')) })

export const setPmsEligible = (code: string, pms_eligible: 'Y' | 'N') =>
  api.PATCH('/api/designations/{code}/pms-eligible', { params: { path: { code } }, body: { pms_eligible } })
