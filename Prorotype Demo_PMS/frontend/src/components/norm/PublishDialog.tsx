import { type ReactNode, useEffect, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { CircleCheck, CircleDashed, Lock, SlidersHorizontal, TriangleAlert, Users } from 'lucide-react'
import { toast } from 'sonner'
import { errorText, fieldErrors } from '@/data/api'
import { type Board, publishPool } from '@/data/normalization'
import { fmt } from '@/lib/format'
import { FOCUS_RING } from '@/lib/focus'
import { pctText } from '@/lib/norm'
import CountedTextarea from '@/components/ds/CountedTextarea'
import FormField from '@/components/ds/FormField'
import { Button } from '@/components/ui/button'
import { Dialog, DialogBody, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'

type Props = { b: Board; open: boolean; onClose: () => void; onShowPending: () => void }

/** One idea per line (BA lead: "đừng nhét 1 dòng … ưu tiên tách dòng các ý"): an icon, then the words. */
function Row({ icon: Icon, children, tone }: { icon: typeof Users; children: ReactNode; tone?: string }) {
  return (
    <li className="flex items-start gap-3">
      <Icon aria-hidden className={`mt-0.5 size-4 shrink-0 ${tone ?? 'text-muted-foreground'}`} />
      <div className="min-w-0 flex-1">{children}</div>
    </li>
  )
}

/** Confirm box of Publish (PM-34; CR-033, decision 0035 B5, C1, C2): what publish does, counted from the backend
 *  (`publish_info`), never a list of codes. People still without a level keep their score (No Change 0%) with the reason
 *  typed here (required only then, BR-24.2); "Xem trong bảng" closes the box and filters the people table on them. When
 *  people still wait for the L1 within the latest date (BR-44.5) the box only says so, with a single Đóng. */
export default function PublishDialog({ b, open, onClose, onShowPending }: Props) {
  const qc = useQueryClient()
  const info = b.publish_info
  const [reason, setReason] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  useEffect(() => { if (open) { setReason(''); setErrors({}) } }, [open])
  const go = async () => {
    setBusy(true)
    const { error } = await publishPool(b.cycle_id, b.revision, info.pending ? reason : null)
    setBusy(false)
    if (error) {
      setErrors(fieldErrors(error)); toast.error(errorText(error))
      if ((error as { code?: string }).code !== 'BR-24.2') await qc.invalidateQueries({ queryKey: ['board'] })
      return
    }
    await Promise.all(['board', 'pools', 'norm-records'].map((k) => qc.invalidateQueries({ queryKey: [k] })))
    toast.success(`Đã publish campus ${b.org_code} (${info.people} nhân viên)`)
    onClose()
  }
  const keep = `${info.no_change.name} ${pctText(info.no_change.pct)}`
  if (info.block) {
    return (
      <Dialog open={open} onOpenChange={(o) => !o && onClose()}>
        <DialogContent className="sm:max-w-xl">
          <DialogHeader>
            <DialogTitle>Chưa publish được campus {b.org_code}</DialogTitle>
            <DialogDescription>Publish được khi mọi nhân viên trong campus đã có L1 rating hoặc đã qua hạn tối đa của L1.</DialogDescription>
          </DialogHeader>
          <DialogBody>
            <ul className="space-y-3 text-sm">
              <Row icon={TriangleAlert} tone="text-amber-700 dark:text-amber-300"><b className="font-semibold">{info.waiting} nhân viên</b> chưa có L1 rating</Row>
              <Row icon={Lock}>L1 còn hạn đánh giá tới <b className="font-semibold">{fmt(info.l1_last_date)}</b></Row>
            </ul>
          </DialogBody>
          <DialogFooter><Button variant="outline" onClick={onClose}>Đóng</Button></DialogFooter>
        </DialogContent>
      </Dialog>
    )
  }
  return (
    <Dialog open={open} onOpenChange={(o) => !o && onClose()}>
      <DialogContent className="sm:max-w-xl">
        <DialogHeader>
          <DialogTitle>Publish campus {b.org_code}?</DialogTitle>
          <DialogDescription>Kiểm lại trước khi công bố kết quả chuẩn hóa.</DialogDescription>
        </DialogHeader>
        <DialogBody>
          <ul className="space-y-3 text-sm">
            <Row icon={Users}><b className="font-semibold">{info.people} nhân viên</b> trong campus {b.org_code}</Row>
            <Row icon={CircleCheck} tone="text-emerald-700 dark:text-emerald-300"><b className="font-semibold">{info.normalized} nhân viên</b> đã áp mức</Row>
            {info.pending > 0 && info.pool_level && (
              <Row icon={SlidersHorizontal}>Mức chung đang áp: <b className="font-semibold">{info.pool_level.name} ({pctText(info.pool_level.pct)})</b>, không tự áp cho nhân viên vào sau</Row>
            )}
            {info.pending > 0 && (
              <Row icon={CircleDashed} tone="text-amber-700 dark:text-amber-300">
                <p><b className="font-semibold">{info.pending} nhân viên</b> chưa áp mức → giữ nguyên điểm ({keep})</p>
                <button type="button" onClick={onShowPending}
                  className={`mt-1 rounded-sm font-medium text-primary underline-offset-4 hover:underline ${FOCUS_RING}`}>Xem trong bảng</button>
              </Row>
            )}
          </ul>
          {info.pending > 0 && (
            <FormField id="pub-reason" label="Lý do giữ nguyên điểm" required error={errors.reason}>
              <CountedTextarea id="pub-reason" rows={3} max={500} value={reason} onChange={(e) => setReason(e.target.value)}
                aria-invalid={!!errors.reason} />
            </FormField>
          )}
          <p className="text-sm font-medium">Sau publish nhân viên thấy kết quả, không chuẩn hóa lại được.</p>
        </DialogBody>
        <DialogFooter>
          <Button variant="outline" onClick={onClose}>Hủy</Button>
          <Button disabled={busy} onClick={go}>Publish</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
