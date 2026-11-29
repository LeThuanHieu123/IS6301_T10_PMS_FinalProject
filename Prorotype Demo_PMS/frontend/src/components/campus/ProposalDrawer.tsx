import { useEffect, useState } from 'react'
import { Plus } from 'lucide-react'
import { errorText, fieldErrors } from '@/data/api'
import { type Outcome, proposeCampus } from '@/data/campus'
import { useKpis, useKras } from '@/data/library'
import type { LevelIn, Template } from '@/data/templates'
import { useTemplateWrite } from '@/data/useTemplateWrite'
import { CODE_PLACEHOLDER } from '@/lib/field'
import { type KraDraft, fromTemplate } from '@/lib/templateDraft'
import { pct, sum } from '@/lib/weights'
import ConfirmBox from '@/components/ds/ConfirmBox'
import OutcomeLines from '@/components/campus/OutcomeLines'
import ProposalRubrics from '@/components/campus/ProposalRubrics'
import Combobox from '@/components/ds/Combobox'
import FormDrawer, { FormActions } from '@/components/ds/FormDrawer'
import FormField from '@/components/ds/FormField'
import RichTextEditor from '@/components/ds/RichTextEditor'
import { StampFields } from '@/components/ds/Stamps'
import KraBlock from '@/components/template/KraBlock'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

type Props = { t: Template; open: boolean; onClose: () => void }

const num = (s: string) => (s.trim() === '' ? null : Number(s))

/** "Đề xuất thay đổi" of the Campus HR (docx 4.4 Configure Template Library or its Rubric, BR-10.1, BR-41.2: no draft,
 *  send or cancel): starts from the bản the tab shows; KRA - KPI in / out (KPI Active of the library only), the two tiers of
 *  weights, rubric riêng per KPI, Ghi chú. Target, cách đo, Auto Rating are read only (BR-10.2). "Gửi duyệt" first asks
 *  the backend to run everything without saving and shows the lines in a small box (BR-39.5), then sends (REQ-…). */
export default function ProposalDrawer({ t, open, onClose }: Props) {
  const c = t.campus!
  const kras = useKras()
  const kpis = useKpis()
  const write = useTemplateWrite()
  const [draft, setDraft] = useState<KraDraft[]>([])
  const [rubrics, setRubrics] = useState<Record<string, LevelIn[]>>({})
  const [note, setNote] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [check, setCheck] = useState<Outcome | null>(null)
  useEffect(() => {
    if (!open) return
    setDraft(fromTemplate(t).kras)
    setRubrics(Object.fromEntries(t.kras.flatMap((k) => k.kpis.filter((p) => p.rubric_campus)
      .map((p) => [p.kpi_code, p.rubric.map((lv) => ({ level_code: lv.level_code, enabled: lv.enabled === 'Y', range_from: lv.range_from, description: lv.description }))]))))
    setNote(''); setErrors({}); setCheck(null)
  }, [open]) // eslint-disable-line react-hooks/exhaustive-deps
  const form = (dry: boolean) => ({
    kras: draft.map((k) => ({ kra_code: k.kra_code, kra_weight: num(k.weight), kpis: k.kpis.map((p) => ({ kpi_code: p.kpi_code as string, weight_in_kra: num(p.weight) })) })),
    rubrics: Object.fromEntries(Object.entries(rubrics).filter(([code]) => draft.some((k) => k.kpis.some((p) => p.kpi_code === code)))),
    note, revision: c.revision, check: dry,
  })
  const tryIt = async () => {
    const r = await proposeCampus(t.template_code, c.org_code, form(true))
    if (r.error) setErrors({ ...fieldErrors(r.error), form: errorText(r.error) })
    else { setErrors({}); setCheck(r.data ?? null) }
  }
  const send = async () => {
    const r = await write(proposeCampus(t.template_code, c.org_code, form(false)), `Đã gửi duyệt bản campus ${t.template_code} (${c.org_code})`)
    setCheck(null)
    if (!r.error) onClose()
  }
  const total = sum(draft.map((k) => k.weight))
  const free = (kras.data?.rows ?? []).filter((k) => k.addable && !draft.some((x) => x.kra_code === k.kra_code))
  const kraOpts = free.map((k) => ({ value: k.kra_code, label: `${k.kra_code} · ${k.kra_name}`, sub: `${k.kpi_count} KPI` }))
  const setKra = (code: string, k: KraDraft) => setDraft(draft.map((x) => (x.kra_code === code ? k : x)))
  return (
    <FormDrawer open={open} onClose={onClose} size="lg" title={`Đề xuất thay đổi · ${t.template_code} (${c.org_code})`}
      description="Chỉ có hiệu lực khi Corporate HR duyệt (BR-10.3). Không lưu nháp: gửi duyệt hoặc hủy (BR-41.2).">
      <div className="space-y-5">
        <div className="grid gap-4 sm:grid-cols-4">
          <FormField id="pr-code" label="Mã yêu cầu"><Input id="pr-code" disabled className="font-mono" placeholder={CODE_PLACEHOLDER} /></FormField>
          <FormField id="pr-tpl" label="Template"><Input id="pr-tpl" disabled value={t.template_code} /></FormField>
          <FormField id="pr-org" label="Campus"><Input id="pr-org" disabled value={c.org_code} /></FormField>
          <FormField id="pr-base" label="Global Version áp dụng"><Input id="pr-base" disabled value={`v${c.latest_version}`} /></FormField>
        </div>
        <section aria-label="KRA - KPI của bản đề xuất" className="space-y-4 rounded-xl border bg-muted/60 p-4">
          <h3 className="text-base font-semibold">KRA - KPI</h3>
          {draft.map((k) => (
            <KraBlock key={k.kra_code} kra={k} errors={errors} library={kpis.data?.rows ?? []} kraOptions={kraOpts}
              onPick={(code) => { const x = kras.data?.rows.find((r) => r.kra_code === code); if (x) setKra(k.kra_code, { ...k, kra_code: x.kra_code, kra_name: x.kra_name }) }}
              onChange={(x) => setKra(k.kra_code, x)} onRemove={() => setDraft(draft.filter((x) => x.kra_code !== k.kra_code))} />
          ))}
          {errors.kras && <p className="text-sm text-destructive">{errors.kras}</p>}
          <p aria-live="polite" className={`text-sm ${total !== 100 ? 'text-destructive' : 'text-muted-foreground'}`}>
            {total !== 100 ? `Tổng trọng số KRA phải đủ 100% để gửi duyệt (đang ${pct(total)}).` : 'Tổng trọng số KRA: 100%.'}
          </p>
          <Combobox id="pr-add-kra" options={kraOpts} value="" searchLabel="Tìm mã, tên KRA" empty="Đã có mọi KRA Active"
            onChange={(code) => { const k = kras.data?.rows.find((x) => x.kra_code === code); if (k) setDraft([...draft, { kra_code: k.kra_code, kra_name: k.kra_name, weight: '', kpis: [] }]) }}
            button={<><Plus className="size-4" />Thêm KRA</>} />
        </section>
        <ProposalRubrics code={t.template_code} kras={draft} campus={c} rubrics={rubrics} onChange={setRubrics} errors={errors} />
        <FormField id="pr-note" label="Ghi chú" error={errors.note}>
          <RichTextEditor id="pr-note" max={1000} value={note} onChange={setNote} aria-invalid={!!errors.note} />
        </FormField>
        <StampFields idPrefix="pr" value={null} />
        {errors.form && <p role="alert" className="text-sm text-destructive">{errors.form}</p>}
      </div>
      <FormActions>
        <Button variant="outline" onClick={onClose}>Hủy</Button>
        <Button onClick={tryIt}>Gửi duyệt</Button>
      </FormActions>
      <ConfirmBox open={!!check} title={`Gửi duyệt bản campus ${t.template_code} (${c.org_code})?`} confirm="Gửi duyệt"
        text={`${check?.lines.length ?? 0} dòng khác bản gốc v${c.latest_version}. Bản đang dùng giữ hiệu lực tới khi Corporate HR duyệt (BR-40.3).`}
        onClose={() => setCheck(null)} onConfirm={send}>
        {check && <OutcomeLines out={check} base={`Bản gốc v${c.latest_version}`} />}
      </ConfirmBox>
    </FormDrawer>
  )
}
