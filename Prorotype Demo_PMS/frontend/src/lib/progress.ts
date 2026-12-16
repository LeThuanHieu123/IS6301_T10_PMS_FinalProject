// Words and numbers of a progress box (BR-17.1, BR-17.6). Only formatting: every number (progress, suggested level,
// milestone, bar fill) comes from the backend (services/rating/progress.py).
import type { MyKpi, Suggestion } from '@/data/midyear'

/** 15 → "15", 94.736842 → "94,74" (vi-VN, at most 2 decimals). */
export const num = (v: number | null | undefined) =>
  v === null || v === undefined ? '—' : v.toLocaleString('vi-VN', { maximumFractionDigits: 2 })

export type CountSpec = { value: number; decimals: number; suffix: string }

/** Number of decimal places shown for a target value (at most 2, matching `num`). */
export function decimalCount(v: number): number {
  const s = Number(v.toFixed(2)).toString()
  const dot = s.indexOf('.')
  return dot < 0 ? 0 : s.length - dot - 1
}

/** Format an intermediate count-up value with fixed decimals so width stays steady during animation. */
export function formatCount(v: number, decimals: number, suffix: string): string {
  return `${v.toLocaleString('vi-VN', { minimumFractionDigits: decimals, maximumFractionDigits: decimals })}${suffix}`
}

/** One progress block for every kind of KPI (decision 0031 B8, CR-028 mục 8, CR-035): the title ("Tiến độ", or "Tiến độ giữa năm"
 *  for a cumulative KPI at Mid-Year, BR-17.6), the figure on the right, the target flag label ("Mục tiêu · …" or "Mốc giữa năm · …"),
 *  the numeric count-up spec, and the rows under the bar (label above value). The figure of a Number KPI is the result with its unit
 *  ("4,2 điểm / 5"), never a %: BR-17.1 makes its progress the achievement itself. A KPI where lower is better with achievement 0 has
 *  no ratio: "Vượt mức" (DR-35). Numbers come from the backend. */
export type ProgressView = {
  title: string
  figure: string
  targetLabel: string
  count: CountSpec | null
  rows: { label: string; value: string }[]
  milestone: { reached: boolean; base: string } | null
}

export function progressView(k: MyKpi, s: Pick<Suggestion, 'progress' | 'milestone'> | null | undefined, achievement: number | null | undefined,
  source: string | null | undefined): ProgressView {
  const unit = k.unit ? ` ${k.unit}` : ''
  const m = s?.milestone ?? null
  const title = m ? 'Tiến độ giữa năm' : 'Tiến độ'
  const targetLabel = m ? `Mốc giữa năm · ${num(m.base)}${unit}` : `Mục tiêu · ${num(k.target)}${unit}`
  if (achievement === null || achievement === undefined || !s) {
    return { title, figure: '—', targetLabel, count: null, rows: [], milestone: null }
  }
  const figure = k.progress_type === 'Number' ? `${num(achievement)}${unit}` : s.progress === null ? 'Vượt mức' : `${num(s.progress)}%`
  const count: CountSpec | null = k.progress_type === 'Number'
    ? { value: achievement, decimals: decimalCount(achievement), suffix: unit }
    : s.progress === null ? null
      : { value: Number(s.progress.toFixed(2)), decimals: decimalCount(s.progress), suffix: '%' }
  const rows = [
    { label: 'Tính theo', value: source === 'l1' ? 'Achievement (Manager)' : 'Achievement (Emp.)' },
    m ? { label: 'So với target cả năm', value: `${num(achievement)} / ${num(k.target)}${unit} (${num(m.year_pct)}%)` }
      : { label: 'So với target', value: `${num(achievement)} / ${num(k.target)}${unit}` },
  ]
  return { title, figure, targetLabel, count, rows, milestone: m ? { reached: m.reached, base: `${num(m.base)}${unit}` } : null }
}

/** "3A · Meets Expectations" from the rubric of the line. */
export function levelLabel(k: MyKpi, code: string | null | undefined): string {
  if (!code) return '—'
  const lv = k.rubric.find((r) => r.level_code === code)
  return lv ? `${code} · ${lv.label}` : code
}
