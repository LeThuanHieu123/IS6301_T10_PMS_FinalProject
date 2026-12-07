import { type ReactElement, cloneElement, useState } from 'react'
import { fieldErrors } from '@/data/api'
import type { PolicyIn } from '@/data/policies'
import { CAMPUSES } from '@/lib/campuses'
import { CODE_PLACEHOLDER } from '@/lib/field'
import RichTextEditor from '@/components/ds/RichTextEditor'
import { StampFields } from '@/components/ds/Stamps'
import type { Stamped } from '@/lib/stamps'
import FormField from '@/components/ds/FormField'
import MultiSelect from '@/components/ds/MultiSelect'
import { FormActions } from '@/components/ds/FormDrawer'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'

type Props = {
  initial: PolicyIn
  code?: string                        // existing policy: its code; new policy: made by the system on save (DR-44)
  locked?: Record<string, string>      // field -> why it is locked now (BR-35.6, BR-35.7, BR-35.11)
  fixedCampuses?: string[]             // campuses with a cycle that fixed the policy: cannot be removed
  stamps?: Stamped | null              // người / thời gian tạo, cập nhật (CR-015 mục 3)
  submitLabel: string
  onSubmit: (v: PolicyIn) => Promise<{ error?: unknown }>
  onCancel: () => void
}

const num = (s: string) => (s.trim() === '' ? null : Number(s))

/** Create / clone / edit form of 8.1. The backend runs every check (BR-35.3, 35.4, 35.7, DR-15) and returns one reason
 *  per field; the form only shows them. Every field is an input (standard section 9, CR-010): the code, the L1 share
 *  worked out by the system and a field locked by the stage are disabled inputs, with the reason under them. */
export default function PolicyForm({ initial, code, locked = {}, fixedCampuses = [], stamps, submitLabel, onSubmit, onCancel }: Props) {
  const [v, setV] = useState<PolicyIn>(initial)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  const set = (patch: Partial<PolicyIn>) => setV((old) => ({ ...old, ...patch }))
  const save = async () => {
    setBusy(true)
    const { error } = await onSubmit(v)
    setBusy(false)
    setErrors(error ? fieldErrors(error) : {})
  }
  const attrs = (id: keyof PolicyIn) => ({ id: `pf-${id}`, 'aria-invalid': !!errors[id], 'aria-describedby': errors[id] || locked[id] ? `pf-${id}-msg` : undefined })
  const field = (id: keyof PolicyIn, label: string, input: ReactElement<{ disabled?: boolean }>, note?: string, className?: string) => (
    <FormField key={id} id={`pf-${id}`} label={label} required error={errors[id]} note={locked[id] ?? note} className={className}>
      {locked[id] ? cloneElement(input, { disabled: true }) : input}
    </FormField>
  )
  const self = v.self_weight === null || v.self_weight === undefined ? null : Number(v.self_weight)
  const l1 = self !== null && Number.isInteger(self) && self >= 0 && self <= 100 ? String(100 - self) : ''
  const numInput = (id: keyof PolicyIn) => (
    <Input {...attrs(id)} type="number" value={(v[id] as number | null | undefined) ?? ''} onChange={(e) => set({ [id]: num(e.target.value) })} />
  )
  return (
    <div className="space-y-5">
      <section className="grid gap-4 md:grid-cols-2">
        <FormField id="pf-code" label="Mã policy">
          <Input id="pf-code" disabled className="font-mono" value={code ?? ''} placeholder={CODE_PLACEHOLDER} />
        </FormField>
        {field('policy_name', 'Tên policy', <Input {...attrs('policy_name')} value={v.policy_name ?? ''} maxLength={80} onChange={(e) => set({ policy_name: e.target.value })} />)}
        {field('appraisal_year', 'Năm đánh giá', numInput('appraisal_year'))}
        <FormField id="pf-campuses" label="Campus áp dụng" required error={errors.campuses}
          note={fixedCampuses.length ? `${fixedCampuses.join(', ')} đã có chu kỳ chốt policy này: không bỏ ra được (BR-35.7)` : 'Một campus chỉ thuộc một policy Active trong cùng năm (BR-35.3)'}>
          <MultiSelect id="pf-campuses" placeholder="Chọn campus" value={v.campuses ?? []} onChange={(campuses) => set({ campuses })}
            invalid={!!errors.campuses} describedBy="pf-campuses-msg"
            options={CAMPUSES.map((c) => ({ value: c, label: c, disabled: fixedCampuses.includes(c), hint: fixedCampuses.includes(c) ? 'Đã có chu kỳ chốt policy này' : undefined }))} />
        </FormField>
        <FormField id="pf-description" label="Mô tả" className="md:col-span-2" error={errors.description}>
          <RichTextEditor id="pf-description" max={500} value={v.description} aria-invalid={!!errors.description}
            aria-describedby={errors.description ? 'pf-description-msg' : undefined} onChange={(x) => set({ description: x })} />
        </FormField>
      </section>
      <section aria-label="Dùng ở Year-End" className="grid gap-4 rounded-xl border bg-muted/60 p-4 md:grid-cols-4">
        <div className="md:col-span-4"><h3 className="text-base font-semibold">Dùng ở Year-End</h3><p className="text-sm text-muted-foreground">Khóa khi một chu kỳ đã chốt policy sang Year-End</p></div>
        {field('self_weight', 'Tỷ lệ self (%)', numInput('self_weight'))}
        <FormField id="pf-l1" label="Tỷ lệ L1 (%)" note={locked.self_weight ?? 'Hệ thống tính: 100 - tỷ lệ self'}>
          <Input id="pf-l1" disabled type="number" value={l1} placeholder="Tự tính" aria-describedby="pf-l1-msg" />
        </FormField>
        {field('self_ext_max_days', 'Số ngày làm việc gia hạn tối đa', numInput('self_ext_max_days'))}
        {field('l1_late_last_date', 'Hạn đánh giá tối đa của L1', <Input {...attrs('l1_late_last_date')} type="date" value={v.l1_late_last_date ?? ''} onChange={(e) => set({ l1_late_last_date: e.target.value || null })} />)}
      </section>
      <section aria-label="Cửa sổ điều chỉnh mục tiêu" className="grid gap-4 rounded-xl border bg-muted/60 p-4 md:grid-cols-4">
        <div className="md:col-span-4"><h3 className="text-base font-semibold">Cửa sổ điều chỉnh mục tiêu</h3><p className="text-sm text-muted-foreground">Ngày lịch; khóa khi chu kỳ bắt đầu giao mục tiêu</p></div>
        {field('goal_lock_days', 'Số ngày khóa trước ngày mở Mid-Year', numInput('goal_lock_days'), undefined, 'md:col-span-2')}
        {field('goal_resubmit_days', 'Số ngày Submit lại mục tiêu', numInput('goal_resubmit_days'), undefined, 'md:col-span-2')}
      </section>
      <FormField id="pf-change_reason" label="Lý do thay đổi" required error={errors.change_reason} note="Mỗi lần lưu là một version ở tab History (BR-35.9)">
        <Textarea {...attrs('change_reason')} rows={2} value={v.change_reason ?? ''} onChange={(e) => set({ change_reason: e.target.value })} />
      </FormField>
      <StampFields idPrefix="pf" value={stamps} />
      <FormActions>
        <Button variant="outline" onClick={onCancel}>Hủy</Button>
        <Button disabled={busy} onClick={save}>{submitLabel}</Button>
      </FormActions>
    </div>
  )
}
