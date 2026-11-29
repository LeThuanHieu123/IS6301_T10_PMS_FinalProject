import { useEffect, useState } from 'react'
import { errorText } from '@/data/api'
import { type Outcome, answerVersion } from '@/data/campus'
import type { Template } from '@/data/templates'
import { useTemplateWrite } from '@/data/useTemplateWrite'
import ConfirmBox from '@/components/ds/ConfirmBox'
import OutcomeLines from '@/components/campus/OutcomeLines'
import FormDrawer, { FormActions } from '@/components/ds/FormDrawer'
import FormField from '@/components/ds/FormField'
import RichTextEditor from '@/components/ds/RichTextEditor'
import { StampFields } from '@/components/ds/Stamps'
import { CODE_PLACEHOLDER } from '@/lib/field'
import { Input } from '@/components/ui/input'
import { Button } from '@/components/ui/button'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import CountBadge from '@/components/ds/CountBadge'

type Props = { t: Template; open: boolean; onClose: () => void }

/** "Version mới v2" (docx 5.2 D, BR-40.3 - 40.5): each item the new bản gốc changed, the value in force next to the new
 *  one, and Theo / Giữ (a KPI attribute only Theo). "Tiếp tục" asks the backend what it means without saving: everything
 *  Theo = Apply now, no approval (Applied; an untouched campus part stays) and the system gives goals; any Giữ = Send for Approval
 *  while the bản đang dùng stays in force. Other changes (name, description, designations, rubric chung) just follow. */
export default function VersionDrawer({ t, open, onClose }: Props) {
  const c = t.campus!
  const write = useTemplateWrite()
  const [keep, setKeep] = useState<string[]>([])
  const [note, setNote] = useState('')
  const [error, setError] = useState('')
  const [check, setCheck] = useState<Outcome | null>(null)
  useEffect(() => { if (open) { setKeep([]); setNote(''); setError(''); setCheck(null) } }, [open])
  const tryIt = async () => {
    const r = await answerVersion(t.template_code, c.org_code, keep, note, c.revision, true)
    if (r.error) setError(errorText(r.error))
    else { setError(''); setCheck(r.data ?? null) }
  }
  const go = async () => {
    const done = check?.needs_approval ? `Đã gửi duyệt bản campus ${t.template_code} (${c.org_code})` : `Đã Apply bản gốc v${c.latest_version} cho ${c.org_code}`
    const r = await write(answerVersion(t.template_code, c.org_code, keep, note, c.revision, false), done)
    setCheck(null)
    if (!r.error) onClose()
  }
  const choose = (key: string, v: string) => setKeep(v === 'Giữ' ? [...keep, key] : keep.filter((k) => k !== key))
  return (
    <FormDrawer open={open} onClose={onClose} size="lg" title={`Version mới v${c.latest_version} · ${t.template_code} (${c.org_code})`}
      description={`Bản đang dùng (v${c.base_version}) giữ hiệu lực tới khi campus xử lý. Theo hết thì áp dụng ngay; giữ giá trị cũ thì phải gửi duyệt.`}>
      <div className="space-y-5">
        <div className="grid gap-4 sm:grid-cols-4">
          <FormField id="vd-code" label="Mã yêu cầu" note="Chỉ khi có mục Giữ"><Input id="vd-code" disabled className="font-mono" placeholder={CODE_PLACEHOLDER} /></FormField>
          <FormField id="vd-tpl" label="Template"><Input id="vd-tpl" disabled value={t.template_code} /></FormField>
          <FormField id="vd-org" label="Campus"><Input id="vd-org" disabled value={c.org_code} /></FormField>
          <FormField id="vd-base" label="Global Version áp dụng"><Input id="vd-base" disabled value={`v${c.latest_version}`} /></FormField>
        </div>
        <section aria-label="Các thay đổi của version mới" className="space-y-3 rounded-xl border bg-muted/60 p-4">
          <h3 className="flex items-center gap-2 text-base font-semibold">Thay đổi<CountBadge n={c.changes.length} /></h3>
          <div className="grid grid-cols-[minmax(0,1fr)_minmax(0,1fr)_minmax(0,1fr)_9rem] gap-3 px-1 text-sm text-muted-foreground">
            <span>Thay đổi</span><span>Đang dùng (v{c.base_version})</span><span>Bản gốc v{c.latest_version}</span><span>Lựa chọn</span>
          </div>
          {c.changes.map((x) => {
            const only = x.choices.length === 1
            return (
              <div key={x.key} className="grid grid-cols-[minmax(0,1fr)_minmax(0,1fr)_minmax(0,1fr)_9rem] items-start gap-3 rounded-lg border bg-card px-3 py-2.5 text-sm">
                <span className="font-medium">{x.item}</span>
                <span className="text-muted-foreground">{x.current ?? '—'}</span>
                <span>{x.new ?? '—'}</span>
                <div>
                  <Select value={keep.includes(x.key) ? 'Giữ' : 'Theo'} disabled={only} onValueChange={(v) => choose(x.key, v)}>
                    <SelectTrigger aria-label={`Lựa chọn cho ${x.item}`} className="w-full"><SelectValue /></SelectTrigger>
                    <SelectContent>{x.choices.map((o) => <SelectItem key={o} value={o}>{o}</SelectItem>)}</SelectContent>
                  </Select>
                  {only && <p className="mt-1 text-xs text-muted-foreground">Thuộc tính KPI chỉ có Theo (BR-40.3)</p>}
                </div>
              </div>
            )
          })}
          {c.info_changes.length > 0 && (
            <p className="text-sm text-muted-foreground">Đi theo bản gốc: {c.info_changes.map((x) => x.item).join(', ')}.</p>
          )}
        </section>
        <FormField id="vd-note" label="Ghi chú" note="Gửi kèm yêu cầu khi có mục Giữ">
          <RichTextEditor id="vd-note" max={1000} value={note} onChange={setNote} />
        </FormField>
        <StampFields idPrefix="vd" value={null} />
        {error && <p role="alert" className="text-sm text-destructive">{error}</p>}
      </div>
      <FormActions>
        <Button variant="outline" onClick={onClose}>Hủy</Button>
        <Button onClick={tryIt}>Tiếp tục</Button>
      </FormActions>
      <ConfirmBox open={!!check} confirm={check?.needs_approval ? 'Gửi duyệt' : 'Apply'}
        title={check?.needs_approval ? `Gửi duyệt phần giữ lại (${keep.length})?` : `Apply bản gốc v${c.latest_version}?`}
        text={check?.needs_approval
          ? 'Phần giữ giá trị cũ phải được Corporate HR duyệt (BR-40.5); duyệt xong Campus HR bấm Apply bản đã duyệt thì mới có hiệu lực, tới lúc đó bản đang dùng vẫn hiệu lực.'
          : `Áp dụng ngay, không cần duyệt: ${t.template_code} tại ${c.org_code} thành ${check?.status_after} và hệ thống giao mục tiêu (BR-40.4).`}
        onClose={() => setCheck(null)} onConfirm={go}>
        {check && <OutcomeLines out={check} base={`Bản gốc v${c.latest_version}`} />}
      </ConfirmBox>
    </FormDrawer>
  )
}
