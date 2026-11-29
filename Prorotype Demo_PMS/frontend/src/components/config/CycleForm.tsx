import { useState } from 'react'
import { fieldErrors } from '@/data/api'
import type { CycleIn } from '@/data/cycles'
import { MILESTONES } from '@/lib/cycleMilestones'
import { CODE_PLACEHOLDER } from '@/lib/field'
import FormField from '@/components/ds/FormField'
import { FormActions } from '@/components/ds/FormDrawer'
import RichTextEditor from '@/components/ds/RichTextEditor'
import { StampFields } from '@/components/ds/Stamps'
import type { Stamped } from '@/lib/stamps'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { CAMPUSES } from '@/lib/campuses'

type Props = {
  initial: CycleIn
  code?: string                          // existing cycle: its code; new cycle: made by the system on save (DR-44)
  chooseCampus?: boolean                 // Corporate HR creating a new cycle picks the campus (DR-45)
  editable: string[] | 'all'             // fields the backend lets this user change now (8.2 detail: editable_fields)
  stamps?: Stamped | null                // người / thời gian tạo, cập nhật (CR-015 mục 3)
  submitLabel: string
  onSubmit: (v: CycleIn) => Promise<{ error?: unknown }>
  onCancel: () => void
}

/** Create / clone / edit form of 8.2: code (made by the system, DR-44), campus, name, Mô tả (CR-015 mục 4) and the 12
 *  dates, grouped by stage; người / thời gian tạo, cập nhật read-only at the end (CR-015 mục 3).
 *  Every field is an input (standard section 9, CR-010): fields the backend keeps locked (an Active cycle only changes
 *  its name and Mid-Year start, BR-35.6) are disabled inputs. The backend checks the date order and returns one reason per field. */
export default function CycleForm({ initial, code, chooseCampus, editable, stamps, submitLabel, onSubmit, onCancel }: Props) {
  const [v, setV] = useState<CycleIn>(initial)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  const can = (f: string) => editable === 'all' || editable.includes(f)
  const save = async () => {
    setBusy(true)
    const { error } = await onSubmit(v)
    setBusy(false)
    setErrors(error ? fieldErrors(error) : {})
  }
  const msg = (f: string) => (errors[f] ? `cf-${f}-msg` : undefined)
  const text = (f: 'cycle_name', label: string, max: number) => (
    <FormField id={`cf-${f}`} label={label} required error={errors[f]}>
      <Input id={`cf-${f}`} maxLength={max} disabled={!can(f)} value={v[f] ?? ''} aria-invalid={!!errors[f]} aria-describedby={msg(f)} onChange={(e) => setV({ ...v, [f]: e.target.value })} />
    </FormField>
  )
  const stages = [...new Set(MILESTONES.map((m) => m.stage))]
  return (
    <div className="space-y-5">
      <section className="grid gap-4 md:grid-cols-3">
        <FormField id="cf-code" label="Mã chu kỳ">
          <Input id="cf-code" disabled className="font-mono" value={code ?? ''} placeholder={CODE_PLACEHOLDER} />
        </FormField>
        <FormField id="cf-org_code" label="Campus" required error={errors.org_code}>
          {chooseCampus
            ? <Select value={v.org_code ?? ''} onValueChange={(c) => setV({ ...v, org_code: c })}>
                <SelectTrigger id="cf-org_code" className="w-full" aria-invalid={!!errors.org_code} aria-describedby={msg('org_code')}><SelectValue placeholder="Chọn campus" /></SelectTrigger>
                <SelectContent>{CAMPUSES.map((c) => <SelectItem key={c} value={c}>{c}</SelectItem>)}</SelectContent>
              </Select>
            : <Input id="cf-org_code" disabled value={v.org_code ?? ''} />}
        </FormField>
        {text('cycle_name', 'Tên chu kỳ', 60)}
      </section>
      <FormField id="cf-description" label="Mô tả" error={errors.description} note="Không bắt buộc; sửa được ở mọi status">
        <RichTextEditor id="cf-description" max={1000} value={v.description} aria-invalid={!!errors.description} aria-describedby="cf-description-msg"
          onChange={(x) => setV((old) => ({ ...old, description: x }))} />
      </FormField>
      {stages.map((stage) => (
        <section key={stage} aria-label={stage} className="grid gap-4 rounded-xl border bg-muted/60 p-4 md:grid-cols-4">
          <h3 className="text-base font-semibold md:col-span-4">{stage}</h3>
          {MILESTONES.filter((m) => m.stage === stage).map((m) => (
            <FormField key={m.field} id={`cf-${m.field}`} label={m.label} required error={errors[m.field]}>
              <Input id={`cf-${m.field}`} type="date" disabled={!can(m.field)} value={v[m.field] ?? ''} aria-invalid={!!errors[m.field]} aria-describedby={msg(m.field)}
                onChange={(e) => setV({ ...v, [m.field]: e.target.value || null })} />
            </FormField>
          ))}
        </section>
      ))}
      <StampFields idPrefix="cf" value={stamps} />
      <FormActions>
        <Button variant="outline" onClick={onCancel}>Hủy</Button>
        <Button disabled={busy} onClick={save}>{submitLabel}</Button>
      </FormActions>
    </div>
  )
}
