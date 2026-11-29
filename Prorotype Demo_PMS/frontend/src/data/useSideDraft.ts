// The side being edited in the Mid-Year block (Employee in menu 6, L1 in menu 5): achievement, level and nhận xét per
// KPI as typed, and the backend's progress / suggestion for the number being typed (POST …/suggest, debounced). Nothing
// is computed here; a new revision of the block (after a save) resets the draft to what the backend stored.
import { useEffect, useRef, useState } from 'react'
import { suggest, type LineIn, type MidYear, type Side, type Suggestion } from '@/data/midyear'

export type Draft = { achievement: string; level: string; note: string; hint: Suggestion | null }

const keyOf = (side: Side) => (side === 'Employee' ? 'self' : 'l1')

function initial(b: MidYear, side: Side): Record<string, Draft> {
  const out: Record<string, Draft> = {}
  for (const k of b.kras.flatMap((x) => x.kpis)) {
    const s = k[keyOf(side)]
    out[k.kpi_code] = {
      achievement: s?.achievement === null || s?.achievement === undefined ? '' : String(s.achievement),
      level: s?.level ?? '', note: s?.note ?? '',
      hint: s ? { progress: s.progress, suggested: s.suggested, milestone: s.milestone, fill: s.fill } : null,
    }
  }
  return out
}

export function useSideDraft(b: MidYear | undefined, side: Side | null) {
  const [draft, setDraft] = useState<Record<string, Draft>>({})
  const [dirty, setDirty] = useState(false)
  const timers = useRef<Record<string, ReturnType<typeof setTimeout>>>({})
  useEffect(() => {
    if (b && side) { setDraft(initial(b, side)); setDirty(false) }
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
      const { data } = await suggest(b.goal_sheet_id, side, kpi, value)
      setDraft((d) => ({ ...d, [kpi]: { ...d[kpi], hint: value.trim() === '' ? null : data ?? d[kpi].hint } }))
    }, 350)
  }
  const lines = (): LineIn[] => Object.entries(draft).map(([kpi_code, x]) => ({
    kpi_code, achievement: x.achievement.trim() === '' ? null : x.achievement.trim(), level: x.level || null, note: x.note || null,
  }))
  return { draft, dirty, setAchievement, setLevel: (k: string, v: string) => patch(k, { level: v }), setNote: (k: string, v: string) => patch(k, { note: v }), lines }
}
