// Words and numbers of a progress box (BR-17.1, BR-17.6). Only formatting: every number (progress, suggested level,
// milestone, bar fill) comes from the backend (services/rating/progress.py).
import type { MyKpi, Suggestion } from '@/data/midyear'

/** 15 → "15", 94.736842 → "94,74" (vi-VN, at most 2 decimals). */
export const num = (v: number | null | undefined) =>
  v === null || v === undefined ? '—' : v.toLocaleString('vi-VN', { maximumFractionDigits: 2 })

/** The words under the progress bar, one thing per line (CR-026 mục F): for a cumulative KPI at Mid-Year (BR-17.6)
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

/** "3A · Meets Expectations" from the rubric of the line. */
export function levelLabel(k: MyKpi, code: string | null | undefined): string {
  if (!code) return '—'
  const lv = k.rubric.find((r) => r.level_code === code)
  return lv ? `${code} · ${lv.label}` : code
}
