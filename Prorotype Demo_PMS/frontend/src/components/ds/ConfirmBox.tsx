import { type ReactNode, useEffect, useState } from 'react'
import FormField from '@/components/ds/FormField'
import { Button } from '@/components/ui/button'
import { Dialog, DialogBody, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import CountedTextarea from '@/components/ds/CountedTextarea'

type Props = {
  open: boolean
  title: string
  text: ReactNode
  confirm: string
  input?: { label: string; note?: string }        // an optional text (comment of the approval, reason of a Withdraw)
  children?: ReactNode                             // more content (lines of a check)
  onConfirm: (text: string) => Promise<unknown>
  onClose: () => void
}

/** Small centred box that asks again before an action (standard section 9: not a form), at most one optional text with
 *  its counter. Used by the bản campus (Duyệt, Withdraw, Apply, Gửi duyệt; INC-4). Frame of every popup (CR-034 B5): the
 *  title alone in the head (X, line under it), the question and the content in the body, the buttons under a line. */
export default function ConfirmBox({ open, title, text, confirm, input, children, onConfirm, onClose }: Props) {
  const [value, setValue] = useState('')
  const [busy, setBusy] = useState(false)
  useEffect(() => { if (open) setValue('') }, [open])
  const go = async () => {
    setBusy(true)
    await onConfirm(value)
    setBusy(false)
  }
  return (
    <Dialog open={open} onOpenChange={(o) => !o && onClose()}>
      <DialogContent className="sm:max-w-2xl">
        <DialogHeader><DialogTitle>{title}</DialogTitle></DialogHeader>
        <DialogBody>
          <DialogDescription className="text-foreground">{text}</DialogDescription>
          {children}
          {input && (
            <FormField id="cb-text" label={input.label} note={input.note}>
              <CountedTextarea id="cb-text" rows={2} max={500} value={value} onChange={(e) => setValue(e.target.value)} />
            </FormField>
          )}
        </DialogBody>
        <DialogFooter>
          <Button variant="outline" onClick={onClose}>Hủy</Button>
          <Button disabled={busy} onClick={go}>{confirm}</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
