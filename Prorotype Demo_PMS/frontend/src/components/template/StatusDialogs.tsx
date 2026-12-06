import { useEffect, useState } from 'react'
import { fieldErrors } from '@/data/api'
import type { Template } from '@/data/templates'
import FormField from '@/components/ds/FormField'
import { Button } from '@/components/ui/button'
import { Dialog, DialogBody, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Textarea } from '@/components/ui/textarea'

type Props = { t: Template; open: 'publish' | 'revoke' | null; onPublish: () => Promise<unknown>; onRevoke: (reason: string) => Promise<{ error?: unknown }>; onClose: () => void }

/** Ask again before Publish (BR-38.6: every campus gets the status New; publishing again makes a new version) and
 *  Revoke (reason required, kept in History; the campuses get Revoked, BR-38.2). */
export default function StatusDialogs({ t, open, onPublish, onRevoke, onClose }: Props) {
  const [reason, setReason] = useState('')
  const [error, setError] = useState<string>()
  useEffect(() => { setReason(''); setError(undefined) }, [open])
  const again = t.status === 'Revoked'
  const revoke = async () => {
    const r = await onRevoke(reason)
    if (r.error) setError(fieldErrors(r.error).reason ?? 'Không revoke được')
    else onClose()
  }
  return (
    <Dialog open={!!open} onOpenChange={(o) => !o && onClose()}>
      <DialogContent>
        {open === 'publish' ? (
          <>
            <DialogHeader>
              <DialogTitle>Publish {t.template_code} {again ? `thành v${(t.version ?? 0) + 1}` : 'v1'}?</DialogTitle>
            </DialogHeader>
            <DialogBody>
              <DialogDescription className="text-foreground">
                {again
                  ? `Publish lại lên version mới; các campus trong Cơ sở áp dụng (${t.applicable_campus_codes.join(', ')}) về status New, bản đang dùng của campus giữ hiệu lực tới khi campus xử lý (BR-38.6, BR-40.3).`
                  : `Các campus trong Cơ sở áp dụng (${t.applicable_campus_codes.join(', ')}) nhận status New. Template Published không sửa trực tiếp: muốn sửa thì Revoke trước (BR-38.2).`}
              </DialogDescription>
            </DialogBody>
            <DialogFooter>
              <Button variant="outline" onClick={onClose}>Hủy</Button>
              <Button onClick={async () => { await onPublish(); onClose() }}>Publish</Button>
            </DialogFooter>
          </>
        ) : (
          <>
            <DialogHeader><DialogTitle>Revoke {t.template_code}?</DialogTitle></DialogHeader>
            <DialogBody>
              <DialogDescription className="text-foreground">Template về Revoked để sửa; campus không sửa, không gửi duyệt, không Apply cho nhân viên mới; goal sheet đã giao giữ nguyên (docx 5.2 B).</DialogDescription>
              <FormField id="rv-reason" label="Lý do Revoke" required error={error} note="Lưu ở tab History">
                <Textarea id="rv-reason" rows={3} value={reason} aria-invalid={!!error} aria-describedby="rv-reason-msg" onChange={(e) => setReason(e.target.value)} />
              </FormField>
            </DialogBody>
            <DialogFooter>
              <Button variant="outline" onClick={onClose}>Hủy</Button>
              <Button variant="destructive" onClick={revoke}>Revoke</Button>
            </DialogFooter>
          </>
        )}
      </DialogContent>
    </Dialog>
  )
}
