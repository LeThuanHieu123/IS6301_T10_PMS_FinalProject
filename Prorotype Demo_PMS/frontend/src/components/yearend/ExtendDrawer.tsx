import { useEffect, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText, fieldErrors } from '@/data/api'
import { extendYearEnd, refreshYearEnd, useYearEnd } from '@/data/yearend'
import { fmt } from '@/lib/format'
import CountedTextarea from '@/components/ds/CountedTextarea'
import FormDrawer, { FormActions } from '@/components/ds/FormDrawer'
import FormField from '@/components/ds/FormField'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

type Props = { id: string | null; onClose: () => void }

/** "2026-10-31" → "2026-11-01": the first date the picker offers is the day after the current due date (BR-34.1, G4.7a F6). */
const dayAfter = (iso: string) => {
  const d = new Date(`${iso}T00:00:00Z`)
  d.setUTCDate(d.getUTCDate() + 1)
  return d.toISOString().slice(0, 10)
}

/** "Gia hạn tự đánh giá" of menu 3 (INC-7a; PM-23, BR-34.1, DR-29, DR-30): the Campus HR (the Corporate HR on a goal sheet of
 *  a Campus HR) moves the Year-End self-rating due date of one person, with a reason. The record's fields are shown locked
 *  (standard section 9); the limits (after the current date, at most the policy's working days after 31/10) are checked by
 *  the backend, which says which field is wrong. */
export default function ExtendDrawer({ id, onClose }: Props) {
  const q = useYearEnd(id)
  const qc = useQueryClient()
  const [due, setDue] = useState('')
  const [reason, setReason] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  useEffect(() => { setDue(''); setReason(''); setErrors({}) }, [id])
  const b = q.data
  const ye = b?.ye
  const save = async () => {
    if (!b) return
    const miss: Record<string, string> = {}
    if (!due) miss.due_date = 'Chọn hạn mới'
    if (!reason.trim()) miss.reason = 'Bắt buộc ghi lý do'
    if (Object.keys(miss).length) { setErrors(miss); return }
    setBusy(true)
    const { data, error } = await extendYearEnd(b.goal_sheet_id, b.revision, due, reason.trim())
    setBusy(false)
    if (error) { setErrors(fieldErrors(error)); toast.error(errorText(error)); return }
    refreshYearEnd(qc, data!)
    toast.success(`Đã gia hạn tự đánh giá của ${b.full_name} tới ${fmt(due)}`)
    onClose()
  }
  return (
    <FormDrawer open={!!id} onClose={onClose} size="md" title="Gia hạn tự đánh giá Year-End"
      description="Dời hạn tự đánh giá Year-End của một nhân viên, kèm lý do (BR-34.1). Chỉ gia hạn được khi hạn hiện tại chưa qua.">
      {q.isError && <p className="text-sm text-destructive">Không mở được goal sheet: {errorText(q.error)}</p>}
      {b && ye && (
        <div className="space-y-5">
          <div className="grid grid-cols-2 gap-4">
            <FormField id="ex-code" label="Mã goal sheet"><Input id="ex-code" value={b.goal_sheet_id} disabled /></FormField>
            <FormField id="ex-emp" label="Nhân viên"><Input id="ex-emp" value={`${b.emp_code} · ${b.full_name}`} disabled /></FormField>
            <FormField id="ex-cur" label="Hạn hiện tại"><Input id="ex-cur" value={fmt(ye.self_due)} disabled /></FormField>
            <FormField id="ex-base" label="Hạn chung của chu kỳ"><Input id="ex-base" value={fmt(ye.base_due)} disabled /></FormField>
          </div>
          <FormField id="ex-due" label="Hạn mới" required error={errors.due_date}
            note={`Đã dùng ${ye.ext_days_used} / ${ye.ext_days_max} ngày làm việc; muộn nhất ${fmt(ye.last_due)} (DR-30)`}>
            <Input id="ex-due" type="date" min={dayAfter(ye.self_due)} max={ye.last_due} value={due} aria-invalid={!!errors.due_date}
              onChange={(e) => { setDue(e.target.value); setErrors({}) }} />
          </FormField>
          <FormField id="ex-reason" label="Lý do" required error={errors.reason}>
            <CountedTextarea id="ex-reason" max={1000} rows={4} value={reason} aria-invalid={!!errors.reason}
              placeholder="Ví dụ: Nghỉ ốm 3 ngày, có giấy của bệnh viện" onChange={(e) => { setReason(e.target.value); setErrors({}) }} />
          </FormField>
          {ye.extended && <p className="text-sm text-muted-foreground">Lần gia hạn gần nhất: {ye.ext_by} · {ye.ext_reason}</p>}
        </div>
      )}
      <FormActions>
        <Button variant="outline" onClick={onClose}>Hủy</Button>
        <Button disabled={busy || !b} onClick={save}>Gia hạn</Button>
      </FormActions>
    </FormDrawer>
  )
}
