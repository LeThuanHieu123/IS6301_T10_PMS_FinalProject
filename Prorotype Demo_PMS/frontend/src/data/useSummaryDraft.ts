// The five boxes of the Tổng kết tab of the side being rated (BR-47.1), as typed. The tab, the Submit button and the page all
// read it from one place, so a Submit never loses what was typed and not yet saved. The draft goes back to what the backend
// stored only when the stored text changes (not on every new revision: saving a KPI must not wipe a half-written box).
import { useEffect, useState } from 'react'
import { toast } from 'sonner'
import { type ApiError, errorText } from '@/data/api'
import { saveSummary, SUMMARY_BOXES, type MidYear, type Side, type SummaryBoxes } from '@/data/midyear'
import { phaseOf } from '@/data/yearend'

const EMPTY: SummaryBoxes = { achievements: '', strengths: '', challenges: '', improvements: '', action_plan: '' }

export function useSummaryDraft(b: MidYear | undefined, side: Side | null) {
  const stored = b && side ? b.summary[side === 'Employee' ? 'self' : 'l1'] : null
  const [v, setV] = useState<SummaryBoxes>(EMPTY)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  const key = stored ? SUMMARY_BOXES.map((k) => stored[k]).join('\u0000') : ''
  useEffect(() => {
    setV(stored ? Object.fromEntries(SUMMARY_BOXES.map((k) => [k, stored[k]])) as SummaryBoxes : EMPTY)
    setErrors({})
  }, [key, b?.goal_sheet_id, side]) // eslint-disable-line react-hooks/exhaustive-deps
  const dirty = !!stored && SUMMARY_BOXES.some((k) => v[k] !== stored[k])
  /** Saves the boxes; returns the block the backend answered with, or null when it refused (the reason is shown). */
  const save = async (revision: number): Promise<MidYear | null> => {
    if (!b || !side) return null
    setBusy(true)
    const { data, error } = await saveSummary(b.goal_sheet_id, side, revision, v, phaseOf(b))
    setBusy(false)
    if (error) {
      setErrors((error as ApiError).fields ?? {})
      toast.error(errorText(error))
      return null
    }
    setErrors({})
    return data ?? null
  }
  /** Typing in a box takes its red reason away; `showErrors` puts the reasons of a refused Submit under the boxes
   *  (keys 'summary.<box>' from the backend, decision 0031 B2). */
  const set = (k: keyof SummaryBoxes, text: string) => {
    setV((old) => ({ ...old, [k]: text }))
    setErrors((old) => { if (!old[k]) return old; const rest = { ...old }; delete rest[k]; return rest })
  }
  const showErrors = (fields: Record<string, string>) =>
    setErrors(Object.fromEntries(Object.entries(fields).filter(([f]) => f.startsWith('summary.')).map(([f, why]) => [f.slice(8), why])))
  return { v, set, dirty, busy, errors, save, showErrors }
}
