// Lưu nháp of ONE KPI line of the side being rated (decision 0027 B6): the drawer of a KPI sends only that line with the
// revision of the block; the answer is the whole block again. A refusal keeps the drawer where it is and puts the reason
// on the KPI (errors[kpi_code]).
import { useState } from 'react'
import { toast } from 'sonner'
import { type ApiError, errorText } from '@/data/api'
import { saveSide, type MidYear, type Side } from '@/data/midyear'
import { phaseOf } from '@/data/yearend'
import type { useSideDraft } from '@/data/useSideDraft'

type Draft = ReturnType<typeof useSideDraft>

export function useKpiSave(b: MidYear | undefined, editing: Side | null, draft: Draft, onDone: (b: MidYear) => void,
  setErrors: (f: (old: Record<string, string>) => Record<string, string>) => void) {
  const [busy, setBusy] = useState(false)
  /** True when saved (or there was nothing to save), false when the backend refused. */
  const save = async (kpi: string): Promise<boolean> => {
    if (!b || !editing) return true
    setBusy(true)
    const { data, error } = await saveSide(b.goal_sheet_id, editing, b.revision, [draft.lineOf(kpi)], phaseOf(b))
    setBusy(false)
    if (error) {
      setErrors((old) => ({ ...old, ...((error as ApiError).fields ?? {}) }))
      toast.error(errorText(error))
      return false
    }
    setErrors((old) => Object.fromEntries(Object.entries(old).filter(([k]) => k !== kpi)))
    onDone(data!)
    toast.success(`Đã lưu nháp ${kpi}`)
    return true
  }
  return { save, busy }
}
