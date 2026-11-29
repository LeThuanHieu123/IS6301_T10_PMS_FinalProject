import { useEffect, useState } from 'react'
import { RotateCcw } from 'lucide-react'
import { fieldErrors } from '@/data/api'
import type { Level, LevelIn } from '@/data/templates'
import RubricLevels from '@/components/template/RubricLevels'
import FormDrawer, { FormActions } from '@/components/ds/FormDrawer'
import { Button } from '@/components/ui/button'

export const toLevels = (rubric: Level[]): LevelIn[] =>
  rubric.map((lv) => ({ level_code: lv.level_code, enabled: lv.enabled === 'Y', range_from: lv.range_from ?? null, description: lv.description }))

/** What is being edited: the rubric of one KPI line, or the rubric chung of the template (in %). */
export type RubricSubject = { title: string; note: string; progressType: string; unit?: string | null; rubric: Level[] | LevelIn[] }

type Props = {
  subject: RubricSubject | null
  onSave: (levels: LevelIn[]) => Promise<{ error?: unknown }>
  onClose: () => void
  saveLabel?: string
  onReset?: (part: 'range' | 'description' | 'both', levels: LevelIn[]) => Promise<LevelIn[] | null>   // bản campus (INC-4): the backend resets (BR-07.2)
  errors?: Record<string, string>           // reasons from the backend already known (a refused proposal)
}

const isLevel = (x: Level | LevelIn): x is Level => typeof (x as Level).enabled === 'string'

/** "Sửa rubric" (BR-06.1), a wide drawer: range and description, Enable Rating per level. Saving a change makes the
 *  rubric Customized; the range rule (BR-08.1) is checked by the backend, each reason under its input. In the proposal
 *  of a campus (INC-4) the levels stay in the proposal until it is sent, and Reset To Default (range only, description
 *  only, or both; BR-07.2) asks the backend for the levels after the reset. */
export default function RubricEditDrawer({ subject, onSave, onClose, saveLabel = 'Lưu rubric', onReset, errors: known }: Props) {
  const [levels, setLevels] = useState<LevelIn[]>([])
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  useEffect(() => {
    if (subject) {
      setLevels(subject.rubric.map((lv) => (isLevel(lv) ? toLevels([lv])[0] : { ...lv })))
      setErrors(known ?? {})
    }
  }, [subject]) // eslint-disable-line react-hooks/exhaustive-deps
  const save = async () => {
    setBusy(true)
    const { error } = await onSave(levels)
    setBusy(false)
    if (error) setErrors(fieldErrors(error))
    else onClose()
  }
  const reset = async (part: 'range' | 'description' | 'both') => {
    const next = onReset ? await onReset(part, levels) : null
    if (next) setLevels(next)
  }
  return (
    <FormDrawer open={!!subject} onClose={onClose} size="lg" title={subject?.title ?? ''}
      description={<>Chỉ nhập from; to tự lấy theo from của mức kế trên. Tắt một mức thì range gộp vào mức bật kế dưới. {subject?.note}</>}>
      {onReset && (
        <div className="mb-4 flex flex-wrap items-center gap-2">
          <span className="mr-1 text-sm text-muted-foreground">Reset To Default (về bản gốc):</span>
          <Button variant="outline" size="sm" onClick={() => reset('range')}><RotateCcw className="size-4" />Chỉ range</Button>
          <Button variant="outline" size="sm" onClick={() => reset('description')}><RotateCcw className="size-4" />Chỉ description</Button>
          <Button variant="outline" size="sm" onClick={() => reset('both')}><RotateCcw className="size-4" />Cả hai</Button>
        </div>
      )}
      {subject && <RubricLevels levels={levels} onChange={setLevels} progressType={subject.progressType} unit={subject.unit} errors={errors} />}
      <FormActions>
        <Button variant="outline" onClick={onClose}>Hủy</Button>
        <Button disabled={busy} onClick={save}>{saveLabel}</Button>
      </FormActions>
    </FormDrawer>
  )
}
