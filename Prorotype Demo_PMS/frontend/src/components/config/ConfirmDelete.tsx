import { Button } from '@/components/ui/button'
import { Dialog, DialogBody, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/dialog'

type Props = { open: boolean; title: string; text: string; confirm: string; onConfirm: () => void; onClose: () => void }

/** Ask again before something that cannot be undone (standard section 8), e.g. deleting a policy. */
export default function ConfirmDelete({ open, title, text, confirm, onConfirm, onClose }: Props) {
  return (
    <Dialog open={open} onOpenChange={(o) => !o && onClose()}>
      <DialogContent>
        <DialogHeader><DialogTitle>{title}</DialogTitle></DialogHeader>
        <DialogBody><DialogDescription className="text-foreground">{text}</DialogDescription></DialogBody>
        <DialogFooter>
          <Button variant="outline" onClick={onClose}>Hủy</Button>
          <Button variant="destructive" onClick={onConfirm}>{confirm}</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
