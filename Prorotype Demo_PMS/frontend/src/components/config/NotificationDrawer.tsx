import { useEffect, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText, fieldErrors } from '@/data/api'
import { type NotificationSetting, saveNotificationSetting } from '@/data/notificationSettings'
import FormDrawer, { FormActions } from '@/components/ds/FormDrawer'
import { StampFields } from '@/components/ds/Stamps'
import CountedTextarea from '@/components/ds/CountedTextarea'
import FormField from '@/components/ds/FormField'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

export const showOffsets = (o: number[] | null | undefined) => (o?.length ? o.map((d) => (d > 0 ? `+${d}` : String(d))).join(', ') : '—')

/** Sửa one notification type of 8.4 in a drawer (decision 0013 A3): content (only the variables of that type) and, for reminders, the days around
 *  the due date (negative = before). Recipients are fixed by the BR: a disabled field (form standard section 9).
 *  `readOnly` (every role but Corporate HR, CR-024): the same fields, all disabled, no variable buttons, only Đóng.
 *  The backend checks everything. */
export default function NotificationDrawer({ row, readOnly = false, onClose }: { row: NotificationSetting | null; readOnly?: boolean; onClose: () => void }) {
  const qc = useQueryClient()
  const [template, setTemplate] = useState('')
  const [offsets, setOffsets] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})
  useEffect(() => {
    setTemplate(row?.template ?? '')
    setOffsets(row?.offset_days?.join(', ') ?? '')
    setErrors({})
  }, [row])
  if (!row) return null
  const reminder = row.group === 'reminder'
  const save = async () => {
    const parts = offsets.split(',').map((s) => s.trim()).filter(Boolean)
    if (reminder && parts.some((s) => !/^[+-]?\d+$/.test(s))) return setErrors({ offset_days: 'Ghi các số nguyên, cách nhau bằng dấu phẩy, ví dụ -3, 0, 7' })
    const { error } = await saveNotificationSetting(row.event_code, { enabled: row.enabled, template, offset_days: reminder ? parts.map(Number) : null })
    if (error) { setErrors(fieldErrors(error)); return toast.error(errorText(error)) }
    toast.success(`Đã lưu thông báo "${row.title}"`)
    qc.invalidateQueries({ queryKey: ['notification-settings'] })
    onClose()
  }
  return (
    <FormDrawer open onClose={onClose} size="sm" title={readOnly ? row.title : `Sửa ${row.title}`}
      description={`${row.when}.${readOnly ? ' Chỉ Corporate HR sửa được; bạn chỉ xem.' : ''}`}>
      <div className="grid gap-4">
        <FormField id="nd-recipients" label="Người nhận" note={`Theo ${row.source}; không đổi ở 8.4`}>
          <Input id="nd-recipients" disabled value={row.recipients.join(', ')} aria-describedby="nd-recipients-msg" />
        </FormField>
        <FormField id="nd-status" label="Status">
          <Input id="nd-status" disabled value={row.enabled ? 'Đang bật' : 'Đang tắt'} />
        </FormField>
        <FormField id="nd-template" label="Mẫu nội dung" required={!readOnly} error={errors.template}>
          <CountedTextarea id="nd-template" rows={4} max={1000} value={template} disabled={readOnly} aria-invalid={!!errors.template}
            aria-describedby={errors.template ? 'nd-template-msg' : undefined} onChange={(e) => setTemplate(e.target.value)} />
        </FormField>
        {!readOnly && <div className="space-y-1.5">
          <div className="text-xs font-medium text-muted-foreground">Biến dùng được (bấm để thêm vào cuối mẫu)</div>
          <div className="flex flex-wrap gap-1.5">
            {row.variables.map((v) => (
              <Button key={v} size="xs" variant="secondary" className="h-7 px-2.5" onClick={() => setTemplate((t) => `${t}{${v}}`)}>{`{${v}}`}</Button>
            ))}
          </div>
        </div>}
        {reminder && (
          <FormField id="nd-offsets" label="Lịch nhắc (ngày so với hạn)" error={errors.offset_days}
            note="Số âm là trước hạn, 0 là đúng ngày hạn, số dương là sau hạn. Ví dụ: -3, 0, 7.">
            <Input id="nd-offsets" value={offsets} disabled={readOnly} aria-invalid={!!errors.offset_days} aria-describedby="nd-offsets-msg" onChange={(e) => setOffsets(e.target.value)} />
          </FormField>
        )}
        <StampFields idPrefix="nd" value={row} parts={['updated']} />
      </div>
      <FormActions>
        {readOnly
          ? <Button variant="outline" onClick={onClose}>Đóng</Button>
          : <><Button variant="outline" onClick={onClose}>Hủy</Button><Button onClick={save}>Lưu thông báo</Button></>}
      </FormActions>
    </FormDrawer>
  )
}
