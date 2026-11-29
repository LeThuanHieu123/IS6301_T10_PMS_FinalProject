import { useState } from 'react'
import { Plus } from 'lucide-react'
import { fieldErrors } from '@/data/api'
import { type KpiIn, useKpis, useKras } from '@/data/library'
import { useDesignations } from '@/data/org'
import type { TemplateIn } from '@/data/templates'
import { CAMPUSES } from '@/lib/campuses'
import { CODE_PLACEHOLDER } from '@/lib/field'
import { type KraDraft, type TemplateDraft, newKey, toForm } from '@/lib/templateDraft'
import { pct, sum } from '@/lib/weights'
import Combobox from '@/components/ds/Combobox'
import RichTextEditor from '@/components/ds/RichTextEditor'
import { StampFields } from '@/components/ds/Stamps'
import type { Stamped } from '@/lib/stamps'
import { FormActions } from '@/components/ds/FormDrawer'
import FormField from '@/components/ds/FormField'
import MultiSelect from '@/components/ds/MultiSelect'
import KraBlock from '@/components/template/KraBlock'
import NewKpiDrawer from '@/components/template/NewKpiDrawer'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

type Props = {
  initial: TemplateDraft
  code?: string                    // existing template; new: TPL-<n> made on save (DR-44)
  version: number | null                   // null until the first publish (decision 0019 B3)
  status: string
  revision?: number                // DR-05: the save carries the revision shown
  stamps?: Stamped | null          // người / thời gian tạo, cập nhật (CR-015 mục 3)
  submitLabel: string
  onSubmit: (form: TemplateIn) => Promise<{ error?: unknown }>
  onCancel: () => void
}

/** Create / edit form of a template bản gốc (Draft, or Revoked: BR-38.3), laid out like the sample UI (CR-014 mục 3):
 *  code / version / status in one even row; name; designations as chips; the KRA - KPI box (one even row per KRA:
 *  KRA, KRA weight, remove; its KPI lines; "+ Thêm KRA" under the rows, the KRA total in red while it is not 100%);
 *  description with its format and counter (CR-015 mục 4); người / thời gian tạo, cập nhật read-only (CR-015 mục 3). Totals may be short when saving (DR-03): Publish checks them. Every reason of a
 *  refused save comes from the backend and is shown under its input. */
export default function TemplateEditor({ initial, code, version, status, revision, stamps, submitLabel, onSubmit, onCancel }: Props) {
  const [d, setD] = useState<TemplateDraft>(initial)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  const [newIn, setNewIn] = useState<KraDraft | null>(null)
  const kras = useKras()
  const kpis = useKpis()
  const designations = useDesignations()
  const total = sum(d.kras.map((k) => k.weight))
  const setKra = (code: string, k: KraDraft) => setD({ ...d, kras: d.kras.map((x) => (x.kra_code === code ? k : x)) })
  const addKra = (code: string) => {
    const k = kras.data?.rows.find((x) => x.kra_code === code)
    if (k) setD({ ...d, kras: [...d.kras, { kra_code: k.kra_code, kra_name: k.kra_name, weight: '', kpis: [] }] })
  }
  const addNewKpi = (kra: KraDraft, v: KpiIn) => setKra(kra.kra_code, {
    ...kra, kpis: [...kra.kpis, { key: newKey(), kpi_code: null, new_kpi: v, weight: '', name: v.kpi_name ?? '', progress_type: v.progress_type ?? '',
      target: v.target === null || v.target === undefined ? null : Number(v.target), unit: v.unit ?? null,
      auto_rating: v.achievement_input === 'Automation' ? 'Y' : 'N', status: 'Draft' }],
  })
  const save = async () => {
    setBusy(true)
    const { error } = await onSubmit(toForm(d, revision))
    setBusy(false)
    setErrors(error ? fieldErrors(error) : {})
  }
  const desOpts = (designations.data ?? []).filter((x) => x.pms_eligible === 'Y' || d.designation_codes.includes(x.designation_code))
    .map((x) => ({ value: x.designation_code, label: `${x.designation_code} · ${x.name_en}`, hint: x.pms_eligible === 'Y' ? undefined : 'Không thuộc PMS (PMS eligible = N)' }))
  const free = (kras.data?.rows ?? []).filter((k) => k.addable && !d.kras.some((x) => x.kra_code === k.kra_code))
  const kraOpts = free.map((k) => ({ value: k.kra_code, label: `${k.kra_code} · ${k.kra_name}`, sub: `${k.kpi_count} KPI` }))
  return (
    <div className="space-y-5">
      <div className="grid gap-4 sm:grid-cols-3">
        <FormField id="te-code" label="Mã template">
          <Input id="te-code" disabled className="font-mono" value={code ?? ''} placeholder={CODE_PLACEHOLDER} />
        </FormField>
        <FormField id="te-version" label="Version"><Input id="te-version" disabled value={version == null ? '—' : `v${version}`} /></FormField>
        <FormField id="te-status" label="Status"><Input id="te-status" disabled value={status} /></FormField>
      </div>
      <FormField id="te-name" label="Tên template" required error={errors.template_name}>
        <Input id="te-name" maxLength={60} value={d.template_name} aria-invalid={!!errors.template_name}
          aria-describedby={errors.template_name ? 'te-name-msg' : undefined} onChange={(e) => setD({ ...d, template_name: e.target.value })} />
      </FormField>
      <div className="grid gap-4 sm:grid-cols-2">
        <FormField id="te-des" label="Chức danh áp dụng" error={errors.designation_codes}>
          <MultiSelect id="te-des" placeholder="Chọn chức danh" options={desOpts} value={d.designation_codes} describedBy="te-des-msg"
            invalid={!!errors.designation_codes} onChange={(v) => setD({ ...d, designation_codes: v })} />
        </FormField>
        <FormField id="te-campus" label="Cơ sở áp dụng" error={errors.applicable_campus_codes}
          note="Bắt buộc khi Publish; Campus HR chỉ thấy template áp cho campus mình">
          <MultiSelect id="te-campus" placeholder="Chọn campus" options={CAMPUSES.map((c) => ({ value: c, label: c }))} value={d.applicable_campus_codes}
            describedBy="te-campus-msg" invalid={!!errors.applicable_campus_codes} onChange={(v) => setD({ ...d, applicable_campus_codes: v })} />
        </FormField>
      </div>
      <section aria-label="KRA - KPI của template" className="space-y-4 rounded-xl border bg-muted/60 p-4">
        <h3 className="text-base font-semibold">KRA - KPI</h3>
        {d.kras.map((k) => (
          <KraBlock key={k.kra_code} kra={k} errors={errors} library={kpis.data?.rows ?? []} kraOptions={kraOpts}
            onPick={(code) => {
              const x = kras.data?.rows.find((r) => r.kra_code === code)
              if (x) setKra(k.kra_code, { ...k, kra_code: x.kra_code, kra_name: x.kra_name })
            }}
            onChange={(x) => setKra(k.kra_code, x)} onRemove={() => setD({ ...d, kras: d.kras.filter((x) => x.kra_code !== k.kra_code) })}
            onNewKpi={() => setNewIn(k)} />
        ))}
        {errors.kras && <p className="text-sm text-destructive">{errors.kras}</p>}
        <p aria-live="polite" className={`text-sm ${total !== 100 ? 'text-destructive' : 'text-muted-foreground'}`}>
          {total !== 100 ? `Tổng trọng số KRA phải đủ 100% để Publish (đang ${pct(total)}).` : 'Tổng trọng số KRA: 100%.'}
        </p>
        <Combobox id="te-add-kra" options={kraOpts} value="" onChange={addKra} searchLabel="Tìm mã, tên KRA" empty="Đã có mọi KRA Active"
          button={<><Plus className="size-4" />Thêm KRA</>} />
      </section>
      <FormField id="te-description" label="Mô tả" error={errors.description}>
        <RichTextEditor id="te-description" max={1500} value={d.description} aria-invalid={!!errors.description}
          aria-describedby={errors.description ? 'te-description-msg' : undefined} onChange={(x) => setD((old) => ({ ...old, description: x }))} />
      </FormField>
      <StampFields idPrefix="te" value={stamps} />
      <FormActions>
        <Button variant="outline" onClick={onCancel}>Hủy</Button>
        <Button disabled={busy} onClick={save}>{submitLabel}</Button>
      </FormActions>
      <NewKpiDrawer kra={newIn && { code: newIn.kra_code, name: newIn.kra_name }} onClose={() => setNewIn(null)}
        onAdd={(v) => newIn && addNewKpi(d.kras.find((x) => x.kra_code === newIn.kra_code) ?? newIn, v)} />
    </div>
  )
}
