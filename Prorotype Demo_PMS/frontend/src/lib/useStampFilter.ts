import { useState } from 'react'
import type { FilterField } from '@/components/ds/FilterBar'
import { type Stamped, monthOf } from '@/lib/stamps'

const ALL = { value: '', label: 'Tất cả' }
type Part = 'created' | 'updated'
const LABEL: Record<Part, [string, string]> = { created: ['Người tạo', 'Tháng tạo'], updated: ['Người cập nhật', 'Tháng cập nhật'] }

/** The four filters of người / thời gian tạo, cập nhật (CR-015 mục 3) for any list. Choices come from the rows on screen
 *  (names, months "01/2026", newest month first). `parts` = ['updated'] for a list nobody creates (8.4). */
export function useStampFilter<T extends Stamped>(rows: T[], parts: Part[] = ['created', 'updated']) {
  const [v, setV] = useState<Record<string, string>>({})
  const set = (k: string) => (x: string) => setV((old) => ({ ...old, [k]: x }))
  const fields: FilterField[] = parts.flatMap((p) => {
    const names = [...new Set(rows.map((r) => r[p]?.name).filter(Boolean) as string[])].sort((a, b) => a.localeCompare(b, 'vi'))
    const months = [...new Set(rows.map((r) => r[p]?.at).filter(Boolean) as string[])].sort().reverse().map(monthOf)
    return [
      { key: `${p}-by`, label: LABEL[p][0], value: v[`${p}-by`] ?? '', onChange: set(`${p}-by`), options: [ALL, ...names.map((n) => ({ value: n, label: n }))] },
      { key: `${p}-month`, label: LABEL[p][1], value: v[`${p}-month`] ?? '', onChange: set(`${p}-month`),
        options: [ALL, ...[...new Set(months)].map((m) => ({ value: m, label: `Tháng ${m}` }))] },
    ]
  })
  const match = (r: T) => parts.every((p) => (!v[`${p}-by`] || r[p]?.name === v[`${p}-by`]) && (!v[`${p}-month`] || monthOf(r[p]?.at) === v[`${p}-month`]))
  const key = parts.map((p) => `${v[`${p}-by`] ?? ''}|${v[`${p}-month`] ?? ''}`).join('|')
  return { fields, match, reset: () => setV({}), key, active: Object.values(v).some(Boolean) }
}
