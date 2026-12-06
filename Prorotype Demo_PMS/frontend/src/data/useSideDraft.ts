// The side being edited in the Mid-Year block (Employee in menu 6, L1 in menu 5): achievement, level and nhận xét per
// KPI as typed, and the backend's progress / suggestion for the number being typed (POST …/suggest, debounced). Nothing
// is computed here; a new revision of the block (after a save) resets the draft to what the backend stored. The drawer
// of a KPI saves one KPI at a time (`lineOf`) and asks `isDirty` before it moves on or closes (decision 0027 B6).
// A KPI without a level of its own shows the backend's suggestion for the number in its box (`levelOf`, decision 0033 D1):
// a suggestion not saved yet (`isPrefilled`) is saved by Lưu only, or with any change made in the drawer.
import { useEffect, useRef, useState } from 'react'
import { suggest, type LineIn, type MidYear, type Side, type Suggestion } from '@/data/midyear'
import { phaseOf } from '@/data/yearend'

// hintOf = the number the hint was asked for: a suggestion still on its way never fills the level of another number
export type Draft = { achievement: string; level: string; note: string; hint: Suggestion | null; hintOf: string }

const keyOf = (side: Side) => (side === 'Employee' ? 'self' : 'l1')

function initial(b: MidYear, side: Side): Record<string, Draft> {
  const out: Record<string, Draft> = {}
  for (const k of b.kras.flatMap((x) => x.kpis)) {
    const s = k[keyOf(side)]
    const achievement = s?.achievement === null || s?.achievement === undefined ? '' : String(s.achievement)
    out[k.kpi_code] = {
      achievement, level: s?.level ?? '', note: s?.note ?? '', hintOf: achievement,
      hint: s ? { progress: s.progress, suggested: s.suggested, milestone: s.milestone, fill: s.fill } : null,
    }
  }
  return out
}

export function useSideDraft(b: MidYear | undefined, side: Side | null) {
  const [draft, setDraft] = useState<Record<string, Draft>>({})
  const [dirty, setDirty] = useState(false)
  const [base, setBase] = useState<Record<string, Draft>>({})
  const timers = useRef<Record<string, ReturnType<typeof setTimeout>>>({})
  useEffect(() => {
    if (b && side) { const d = initial(b, side); setDraft(d); setBase(d); setDirty(false) }
  }, [b?.goal_sheet_id, b?.revision, side]) // eslint-disable-line react-hooks/exhaustive-deps
  const patch = (kpi: string, p: Partial<Draft>) => {
    setDraft((d) => ({ ...d, [kpi]: { ...d[kpi], ...p } }))
    setDirty(true)
  }
  const setAchievement = (kpi: string, value: string) => {
    patch(kpi, { achievement: value })
    clearTimeout(timers.current[kpi])
    if (!b || !side) return
    timers.current[kpi] = setTimeout(async () => {
      const { data } = await suggest(b.goal_sheet_id, side, kpi, value, phaseOf(b))
      const fresh = value.trim() === '' ? { hint: null, hintOf: value } : data ? { hint: data, hintOf: value } : {}
      setDraft((d) => ({ ...d, [kpi]: { ...d[kpi], ...fresh } }))
    }, 350)
  }
  /** The level the form shows: the one picked or saved, else the backend's suggestion for the number now in the box. */
  const levelOf = (k: string): string => {
    const x = draft[k]
    if (!x) return ''
    return x.level || (x.hint && x.hintOf.trim() === x.achievement.trim() ? x.hint.suggested ?? '' : '')
  }
  /** A suggested level shown but not saved: Lưu saves it, Trước / Sau without a change do not (decision 0033 D1). */
  const isPrefilled = (k: string) => !!draft[k] && !draft[k].level && !!levelOf(k)
  const lineOf = (kpi_code: string): LineIn => {
    const x = draft[kpi_code]
    return { kpi_code, achievement: x.achievement.trim() === '' ? null : x.achievement.trim(), level: levelOf(kpi_code) || null, note: x.note || null }
  }
  const lines = (): LineIn[] => Object.keys(draft).map(lineOf)
  /** True when the box, the level or the nhận xét of this KPI differs from what the backend stored. */
  const isDirty = (k: string) => !!draft[k] && !!base[k] && (draft[k].achievement !== base[k].achievement || draft[k].level !== base[k].level || draft[k].note !== base[k].note)
  /** Throw the typing of one KPI away ("Bỏ thay đổi chưa lưu"). */
  const reset = (k: string) => setDraft((d) => ({ ...d, [k]: base[k] ?? d[k] }))
  return { draft, dirty, isDirty, isPrefilled, levelOf, lineOf, reset, setAchievement, setLevel: (k: string, v: string) => patch(k, { level: v }), setNote: (k: string, v: string) => patch(k, { note: v }), lines }
}
