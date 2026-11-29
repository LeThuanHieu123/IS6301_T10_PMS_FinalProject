import { useEffect, useState } from 'react'
import { fieldErrors } from '@/data/api'
import type { RequestDetail } from '@/data/campus'
import CountedTextarea from '@/components/ds/CountedTextarea'
import FormDrawer, { FormActions } from '@/components/ds/FormDrawer'
import FormField from '@/components/ds/FormField'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

type Props = { r: RequestDetail; open: boolean; onClose: () => void; onReject: (reason: string, lines: Record<string, string>) => Promise<{ error?: unknown }> }

/** "Từ chối REQ-…" (BR-11.1): the reason is required; a reason per line is optional (grey box, one even row per line).
 *  No partial approval and no editing of the request (BR-11.2): the campus fixes it and sends again. */
export default function RejectDrawer({ r, open, onClose, onReject }: Props) {
  const [reason, setReason] = useState('')
  const [lines, setLines] = useState<Record<string, string>>({})
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  useEffect(() => { if (open) { setReason(''); setLines({}); setErrors({}) } }, [open])
  const save = async () => {
    setBusy(true)
    const out = await onReject(reason, Object.fromEntries(Object.entries(lines).filter(([, v]) => v.trim())))
    setBusy(false)
    if (out.error) setErrors(fieldErrors(out.error))
    else onClose()
  }
  return (
    <FormDrawer open={open} onClose={onClose} size="md" title={`Từ chối ${r.req_code}`}
      description={`${r.template_code} · ${r.org_code}: campus sửa rồi gửi lại; không duyệt từng phần (BR-11).`}>
      <div className="space-y-5">
        <FormField id="rj-reason" label="Lý do từ chối" required error={errors.reason}>
          <CountedTextarea id="rj-reason" max={500} rows={3} value={reason} aria-invalid={!!errors.reason}
            aria-describedby={errors.reason ? 'rj-reason-msg' : undefined} onChange={(e) => setReason(e.target.value)} />
        </FormField>
        <section aria-label="Lý do từng dòng" className="space-y-3 rounded-xl border bg-muted/60 p-4">
          <h3 className="text-base font-semibold">Lý do từng dòng (không bắt buộc)</h3>
          {r.lines.map((x, i) => (
            <div key={x.key} className="grid grid-cols-[minmax(0,1fr)_minmax(0,1.2fr)] items-start gap-3">
              <div className="pt-2 text-sm">
                <div className="font-medium">{x.item}</div>
                <div className="text-muted-foreground">{x.old ?? '—'} → {x.new ?? '—'}</div>
              </div>
              <FormField id={`rj-line-${i}`} label="Lý do của dòng này">
                <Input id={`rj-line-${i}`} maxLength={500} value={lines[x.key] ?? ''} onChange={(e) => setLines({ ...lines, [x.key]: e.target.value })} />
              </FormField>
            </div>
          ))}
        </section>
      </div>
      <FormActions>
        <Button variant="outline" onClick={onClose}>Hủy</Button>
        <Button variant="destructive" disabled={busy} onClick={save}>Từ chối yêu cầu</Button>
      </FormActions>
    </FormDrawer>
  )
}
