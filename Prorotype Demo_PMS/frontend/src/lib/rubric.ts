// Words of a rubric range (docx 6.3, sheet Rating_Scale): "Từ 130% trở lên", "Từ 115% đến dưới 130%", "Đúng 100%",
// "Dưới 70%"; KPI Number in its unit ("Từ 4.8 điểm / 5 trở lên"). Only display: the range rule lives in the backend.
import type { Level } from '@/data/templates'

export const LEVELS = ['1A', '1B', '2A', '2B', '3A', '3B', '4A', '4B', '5A', '5B'] as const

/** 130 → "130%" (Percentage), 4.8 → "4.8 điểm / 5" (Number). */
export function amount(v: number, progressType: string, unit: string | null | undefined): string {
  const n = Number(v.toFixed(4)).toString()
  return progressType === 'Number' ? `${n}${unit ? ` ${unit}` : ''}` : `${n}%`
}

/** Text of one range; `fromOpen` = the value itself belongs to the exact level below ("Trên 100%"),
 *  `toIncluded` = the upper value is in the range (a level that is off and exact merged into this one). */
export function rangeText(from: number | null, to: number | null, pt: string, unit?: string | null, fromOpen = false, toIncluded = false): string {
  const a = (v: number) => amount(v, pt, unit)
  if (from === null && to === null) return '—'
  if (from === null) return `Dưới ${a(to!)}`
  const start = `${fromOpen ? 'Trên' : 'Từ'} ${a(from)}`
  if (to === null) return `${start} trở lên`
  if (from === to && !fromOpen) return `Đúng ${a(from)}`
  return `${start} đến ${toIncluded ? '' : 'dưới '}${a(to)}`
}

/** Range a level really covers after Enable Rating (BR-09.1): own range, or "gộp vào 1B" for a level that is off. */
export function effectiveText(lv: Level, pt: string, unit?: string | null): string {
  if (lv.merged_into) return `Đã tắt · range gộp vào ${lv.merged_into}`
  return rangeText(lv.eff_from ?? null, lv.eff_to ?? null, pt, unit, lv.eff_from_exclusive, lv.eff_to_inclusive)
}
