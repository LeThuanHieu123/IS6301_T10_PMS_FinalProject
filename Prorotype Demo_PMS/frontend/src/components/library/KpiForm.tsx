import { type ReactElement, cloneElement, useState } from 'react'
import { fieldErrors } from '@/data/api'
import type { Kpi, KpiIn } from '@/data/library'
import { CODE_PLACEHOLDER } from '@/lib/field'
import { FormActions } from '@/components/ds/FormDrawer'
import FormField from '@/components/ds/FormField'
import RichTextEditor from '@/components/ds/RichTextEditor'
import { StampFields } from '@/components/ds/Stamps'
import type { Stamped } from '@/lib/stamps'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

type Opt = { value: string; label: string }
type Props = {
  initial: KpiIn
  kras: Opt[]
  code?: string                         // existing KPI; new KPI: made by the system on save (DR-44)
  status?: string                       // Draft for a new KPI
  locked?: Record<string, string>       // field -> why (BR-42.2: KPI in a Published template)
  kraNote?: string                      // why the KRA cannot change (chosen once / the KRA block of the template)
  stamps?: Stamped | null               // người / thời gian tạo, cập nhật of a saved KPI (CR-015 mục 3)
  submitLabel: string
  onSubmit: (v: KpiIn) => Promise<{ error?: unknown }>
  onCancel: () => void
}

/** Values of a new KPI form (menu 2.1 and the drawer "Tạo KPI mới" of a template). */
export const BLANK_KPI: KpiIn = {
  kra_code: null, kpi_name: '', description: '', unit: '', progress_type: 'Percentage', direction: 'Higher', cumulative: 'N',
  target: null, achievement_input: 'Manual', data_source: '',
}

/** Form values of a saved KPI (drawer "Sửa"). */
export const kpiToForm = (k: Kpi): KpiIn => ({
  kra_code: k.kra_code, kpi_name: k.kpi_name, description: k.description, unit: k.unit, progress_type: k.progress_type,
  direction: k.direction, cumulative: k.cumulative, target: k.target, achievement_input: k.achievement_input, data_source: k.data_source,
})

const CHOICES: Record<string, Opt[]> = {
  progress_type: [{ value: 'Percentage', label: 'Percentage (achievement ÷ target)' }, { value: 'Number', label: 'Number (achievement thuần)' }],
  direction: [{ value: 'Higher', label: 'Higher (càng cao càng tốt)' }, { value: 'Lower', label: 'Lower (càng thấp càng tốt)' }],
  cumulative: [{ value: 'N', label: 'N' }, { value: 'Y', label: 'Y (cộng dồn qua các tháng)' }],
  achievement_input: [{ value: 'Manual', label: 'Manual (nhập tay khi đánh giá)' }, { value: 'Automation', label: 'Automation (đồng bộ tự động)' }],
}

/** Create / edit form of a KPI (menu 2.1, also the drawer "Tạo KPI mới" of a template), shown in a FormDrawer. Every field is a field
 *  (standard section 9): the code made by the system, the status, the KRA chosen once and the attributes locked by a
 *  Published template (BR-42.2) are disabled inputs with the reason under them. The backend runs every check. */
export default function KpiForm({ initial, kras, code, status = 'Draft', locked = {}, kraNote, stamps, submitLabel, onSubmit, onCancel }: Props) {
  const [v, setV] = useState<KpiIn>(initial)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  const set = (patch: Partial<KpiIn>) => setV((old) => ({ ...old, ...patch }))
  const save = async () => {
    setBusy(true)
    const { error } = await onSubmit(v)
    setBusy(false)
    setErrors(error ? fieldErrors(error) : {})
  }
  const id = (f: string) => `kf-${f}`
  const attrs = (f: keyof KpiIn) => ({ id: id(f), 'aria-invalid': !!errors[f], 'aria-describedby': errors[f] || locked[f] ? `${id(f)}-msg` : undefined })
  const field = (f: keyof KpiIn, label: string, input: ReactElement<{ disabled?: boolean }>, note?: string, wide = false, required = true) => (
    <FormField key={f} id={id(f)} label={label} required={required} error={errors[f]} note={locked[f] ?? note} className={wide ? 'md:col-span-2' : ''}>
      {locked[f] ? cloneElement(input, { disabled: true }) : input}
    </FormField>
  )
  const choice = (f: keyof KpiIn, disabled = false) => (
    <Select value={(v[f] as string | null | undefined) ?? ''} disabled={disabled} onValueChange={(x) => set({ [f]: x })}>
      <SelectTrigger {...attrs(f)} className="w-full"><SelectValue placeholder={f === 'kra_code' ? 'Chọn KRA' : 'Chọn'} /></SelectTrigger>
      <SelectContent>{(f === 'kra_code' ? kras : CHOICES[f]).map((o) => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}</SelectContent>
    </Select>
  )
  const text = (f: keyof KpiIn, max: number) => (
    <Input {...attrs(f)} maxLength={max} value={(v[f] as string | null | undefined) ?? ''} onChange={(e) => set({ [f]: e.target.value })} />
  )
  return (
    <div>
      <div className="grid gap-4 md:grid-cols-2">
        <FormField id={id('code')} label="Mã KPI">
          <Input id={id('code')} disabled className="font-mono" value={code ?? ''} placeholder={CODE_PLACEHOLDER} />
        </FormField>
        <FormField id={id('kra_code')} label="KRA" required error={errors.kra_code} note={kraNote}>{choice('kra_code', !!kraNote)}</FormField>
        {field('kpi_name', 'Tên KPI', text('kpi_name', 100), undefined, true)}
        {field('description', 'Mô tả', <RichTextEditor {...attrs('description')} max={500} value={v.description} onChange={(x) => set({ description: x })} />, undefined, true)}
        {field('unit', 'Đơn vị', text('unit', 20), 'Ví dụ: %, điểm / 5, giờ', false, false)}
        {field('target', 'Target (cả năm)', <Input {...attrs('target')} type="number" step="any" value={v.target ?? ''} onChange={(e) => set({ target: e.target.value === '' ? null : Number(e.target.value) })} />, 'Theo đơn vị của KPI; mọi template dùng chung')}
        {field('progress_type', 'Cách đo', choice('progress_type'))}
        {field('direction', 'Chiều tốt', choice('direction'), 'Lower chỉ dùng với cách đo Percentage (BR-42.4)')}
        {field('cumulative', 'Cộng dồn trong năm', choice('cumulative'), 'Chỉ cách đo Percentage được cộng dồn (BR-42.3)')}
        {field('achievement_input', 'Auto Rating', choice('achievement_input'))}
        {field('data_source', 'Nguồn dữ liệu', text('data_source', 60), 'Bắt buộc khi Automation', false, v.achievement_input === 'Automation')}
        <FormField id={id('status')} label="Status" note={code ? 'Đổi bằng Kích hoạt / Hủy kích hoạt' : 'KPI mới ở Draft'}>
          <Input id={id('status')} disabled value={status} aria-describedby={`${id('status')}-msg`} />
        </FormField>
        <div className="md:col-span-2"><StampFields idPrefix="kf" value={stamps} /></div>
      </div>
      <FormActions>
        <Button variant="outline" onClick={onCancel}>Hủy</Button>
        <Button disabled={busy} onClick={save}>{submitLabel}</Button>
      </FormActions>
    </div>
  )
}
