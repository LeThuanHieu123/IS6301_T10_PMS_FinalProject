// Menu 8.3: accounts, roles, lock / unlock (Corporate HR only; the backend checks PM-03 on every call).
import { useQuery } from '@tanstack/react-query'
import { api } from '@/data/api'
import type { components } from '@/data/schema'

export type Account = components['schemas']['ManagedAccountOut']
export type RoleScopes = components['schemas']['RoleScopesOut']
export type ManualRole = 'CHR' | 'CAHR'
export type Campus = 'C01' | 'C02' | 'C03' | 'C04' | 'C05'

export const useAccounts = () => useQuery({ queryKey: ['accounts'], queryFn: async () => (await api.GET('/api/accounts')).data ?? [] })

export const useRoleScopes = () => useQuery({ queryKey: ['role-scopes'], queryFn: async () => (await api.GET('/api/roles/scopes')).data })

export const createAccount = (emp_code: string, manual_roles: ManualRole[], campuses: Campus[], note: string) =>
  api.POST('/api/accounts', { body: { emp_code, manual_roles, campuses, note } })

/** Sửa an account: manual roles, campuses of Corporate HR and Ghi chú (CR-015 mục 4). */
export const editRoles = (username: string, manual_roles: ManualRole[], campuses: Campus[], note: string) =>
  api.PATCH('/api/accounts/{username}', { params: { path: { username } }, body: { manual_roles, campuses, note } })

export const lockAccount = (username: string) => api.POST('/api/accounts/{username}/lock', { params: { path: { username } } })

export const unlockAccount = (username: string) => api.POST('/api/accounts/{username}/unlock', { params: { path: { username } } })
