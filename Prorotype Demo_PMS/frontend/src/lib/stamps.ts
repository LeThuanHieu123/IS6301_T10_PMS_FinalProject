// Người / thời gian tạo và cập nhật of a record (CR-015 mục 3). The backend writes them when a save succeeds (like a
// code); the screen only shows them: a column pair in lists, four filters, four read-only fields in forms.
import type { components } from '@/data/schema'

export type Stamp = components['schemas']['Stamp']
export type Stamped = { created?: Stamp | null; updated?: Stamp | null }

/** "2026-01-03T09:15+07:00" → "03/01/2026 09:15" (system date + real time of day, ADR-10). */
export function fmtAt(iso: string | null | undefined): string {
  if (!iso) return ''
  const [d, t = ''] = iso.split('T')
  const [y, m, day] = d.split('-')
  return `${day}/${m}/${y}${t ? ` ${t.slice(0, 5)}` : ''}`
}

/** Month of a stamp for the filters: "2026-01-03T…" → "01/2026". */
export const monthOf = (iso: string | null | undefined) => (iso ? `${iso.slice(5, 7)}/${iso.slice(0, 4)}` : '')

/** "03/01/2026 09:15 · Phạm Đức Long", or '' before the first save. */
export const stampText = (s: Stamp | null | undefined) => (s ? `${fmtAt(s.at)} · ${s.name}` : '')
