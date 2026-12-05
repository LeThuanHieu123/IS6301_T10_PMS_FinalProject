// Words and numbers of a progress box (BR-17.1, BR-17.6). Only formatting: every number (progress, suggested level,
// milestone, bar fill) comes from the backend (services/rating/progress.py).
import type { MyKpi, Suggestion } from '@/data/midyear'

/** 15 → "15", 94.736842 → "94,74" (vi-VN, at most 2 decimals). */
export const num = (v: number | null | undefined) =>
  v === null || v === undefined ? '—' : v.toLocaleString('vi-VN', { maximumFractionDigits: 2 })

/** Kept for the Year-End screens of PR #3 (INC-7) until they move to `progressView`; the Mid-Year drawer no longer uses it.
 *  The words under the progress bar, one thing per line (CR-026 mục F): for a cumulative KPI at Mid-Year (BR-17.6)
 *  "Tiến độ giữa năm: 100%", "Mốc giữa năm: Đạt", "Cả năm: 15 / 30 giờ (50%)"; for a Percentage KPI "Progress 94,74%"; for a
 *  Number KPI "Kết quả 4,5 / target 4,2 điểm / 5". Same numbers as before, only split into lines. */
export function progressLines(k: MyKpi, s: Pick<Suggestion, 'progress' | 'milestone'>, achievement: number | null | undefined): string[] {
  if (achievement === null || achievement === undefined) return ['—']
  const unit = k.unit ? ` ${k.unit}` : ''
  if (k.progress_type === 'Number') return [`Kết quả ${num(achievement)} / target ${num(k.target)}${unit}`]
  if (s.milestone) {
    const p = s.progress === null ? 'vượt' : `${num(s.progress)}%`
    return [`Tiến độ giữa năm: ${p}`, `Mốc giữa năm: ${s.milestone.reached ? 'Đạt' : 'Chưa đạt'}`,
      `Cả năm: ${num(achievement)} / ${num(k.target)}${unit} (${num(s.milestone.year_pct)}%)`]
  }
  return [s.progress === null ? 'Progress: vượt mức (achievement 0, càng thấp càng tốt)' : `Progress ${num(s.progress)}%`]
}

/** One progress block for every kind of KPI (decision 0031 B8, CR-028 mục 8): the title ("Tiến độ", or "Tiến độ giữa năm" for
 *  a cumulative KPI at Mid-Year, BR-17.6), the figure on the right and the rows under the bar (label above value). The figure
 *  of a Number KPI is the result with its unit ("4,2 điểm / 5"), never a %: BR-17.1 makes its progress the achievement itself.
 *  A KPI where lower is better with achievement 0 has no ratio: "Vượt mức" (DR-35). Numbers come from the backend. */
export type ProgressView = { title: string; figure: string; rows: { label: string; value: string }[]; milestone: { reached: boolean; base: string } | null }

export function progressView(k: MyKpi, s: Pick<Suggestion, 'progress' | 'milestone'> | null | undefined, achievement: number | null | undefined,
  source: string | null | undefined): ProgressView {
  const unit = k.unit ? ` ${k.unit}` : ''
  const m = s?.milestone ?? null
  const title = m ? 'Tiến độ giữa năm' : 'Tiến độ'
  if (achievement === null || achievement === undefined || !s) return { title, figure: '—', rows: [], milestone: null }
  const figure = k.progress_type === 'Number' ? `${num(achievement)}${unit}` : s.progress === null ? 'Vượt mức' : `${num(s.progress)}%`
  const rows = [
    { label: 'Tính theo', value: source === 'l1' ? 'Achievement (Manager)' : 'Achievement (Emp.)' },
    m ? { label: 'So với target cả năm', value: `${num(achievement)} / ${num(k.target)}${unit} (${num(m.year_pct)}%)` }
      : { label: 'So với target', value: `${num(achievement)} / ${num(k.target)}${unit}` },
  ]
  return { title, figure, rows, milestone: m ? { reached: m.reached, base: `${num(m.base)}${unit}` } : null }
}

/** "3A · Meets Expectations" from the rubric of the line. */
export function levelLabel(k: MyKpi, code: string | null | undefined): string {
  if (!code) return '—'
  const lv = k.rubric.find((r) => r.level_code === code)
  return lv ? `${code} · ${lv.label}` : code
}
