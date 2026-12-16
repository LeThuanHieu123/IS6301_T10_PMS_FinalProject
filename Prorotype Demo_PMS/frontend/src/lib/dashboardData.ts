// Reading the report tables of menu 1 (INC-9). The backend sends every report as titled tables (the same rows go to
// Excel); the charts only pick columns out of them by their header, never compute a business figure of their own.
import type { DashboardMetric, DashboardTable } from '@/data/dashboard'
import { fmtAt } from '@/lib/stamps'

export type Cell = DashboardTable['rows'][number][number]

const decimal = new Intl.NumberFormat('vi-VN', { maximumFractionDigits: 2 })

/** Link to a D page of the chosen cycle. */
export const reportPath = (id: string, year: number) => `/dashboard/reports/${id}?year=${year}`

/** The table of a report with this title, if the backend sent it. */
export const byTitle = (tables: DashboardTable[], title: string) => tables.find((t) => t.title === title)

/** Value of a column (by its header) in a row; null when the column is missing. */
export function pick(table: DashboardTable, row: Cell[], column: string): Cell {
  const i = table.columns.indexOf(column)
  return i < 0 ? null : row[i] ?? null
}

/** Number of a cell; null for an empty cell, a word or a yes/no. */
export function num(value: Cell): number | null {
  if (value === null || typeof value === 'boolean') return null
  const n = Number(value)
  return Number.isFinite(n) ? n : null
}

/** "89,47" (Vietnamese comma, at most 2 decimals). Whole numbers keep no thousands dot: 2026 stays 2026, not 2.026. */
export const numText = (n: number) => (Number.isInteger(n) ? String(n) : decimal.format(n))

/** "89,47%"; null → "—". */
export const pctText = (n: number | null) => (n === null ? '—' : `${numText(n)}%`)

/** Text of a table cell: — when empty, Có / Không, numbers as numText, ISO dates as dd/mm/yyyy, timestamps as dd/mm/yyyy HH:mm. */
export function cellText(value: Cell): string {
  if (value === null) return '—'
  if (typeof value === 'boolean') return value ? 'Có' : 'Không'
  if (typeof value === 'number' || /^-?\d+(\.\d+)?$/.test(value)) return numText(Number(value))
  if (/^-?\d+(\.\d+)?%$/.test(value)) return pctText(Number(value.slice(0, -1)))
  if (/^\d{4}-\d\d-\d\d$/.test(value)) return value.split('-').reverse().join('/')
  if (/^\d{4}-\d\d-\d\dT\d\d:\d\d/.test(value)) return fmtAt(value)
  return value
}

/** Count of rows whose column is true (Đã nộp, Đang gia hạn…). */
export const countTrue = (table: DashboardTable, column: string) => table.rows.filter((r) => pick(table, r, column) === true).length

/** Sum of a number column (totals of D2, D10). */
export const sum = (table: DashboardTable, column: string) => table.rows.reduce((n, r) => n + (num(pick(table, r, column)) ?? 0), 0)

/** Distinct values of a column in their first order (the groups Campus / Phòng ban / L1 of D1, D5). */
export const distinct = (table: DashboardTable, column: string) =>
  [...new Set(table.rows.map((r) => String(pick(table, r, column) ?? '')))].filter(Boolean)

// Overview metrics: the phase of each campus, the 8 progress steps ("count/n nhân viên"), and the other counts.
export const isPhase = (m: DashboardMetric) => m.label.startsWith('Giai đoạn · ')
export const isStep = (m: DashboardMetric) => m.report === 'D1' && /^\d+\/\d+ nhân viên$/.test(m.note ?? '')
