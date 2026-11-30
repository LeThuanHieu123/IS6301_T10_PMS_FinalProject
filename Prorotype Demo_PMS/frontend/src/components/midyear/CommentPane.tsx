import { type ReactNode, useEffect, useRef } from 'react'
import { Lock } from 'lucide-react'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { addComment, type CommentOut, type MidYear } from '@/data/midyear'
import CommentComposer from '@/components/midyear/CommentComposer'
import CommentList from '@/components/midyear/CommentList'

const total = (c: CommentOut): number => 1 + c.replies.reduce((n, r) => n + total(r), 0)   // the comment and every reply under it

type Props = {
  b: MidYear
  kpi: string | null                               // the KPI the box writes into; null = comment chung
  items: CommentOut[]
  onDone: (b: MidYear) => void
  chip?: (c: CommentOut) => ReactNode
  hint?: string                                    // under the box ("Gửi vào Comment chung")
  empty?: string
}

/** A talk in a frame that fills its parent (the drawer): the comments scroll, oldest on top and newest at the bottom (the
 *  view starts at the bottom), the writing box sticks to the bottom. Comments closed (BR-16.4) or not for this reader:
 *  no box, no buttons, one line saying why (the backend's reason). */
export default function CommentPane({ b, kpi, items, onDone, chip, hint, empty }: Props) {
  const open = b.allowed_actions.includes('comment')
  const end = useRef<HTMLDivElement>(null)
  const size = items.reduce((n, c) => n + total(c), 0)
  useEffect(() => { end.current?.scrollIntoView({ block: 'end' }) }, [size, kpi])
  const send = async (text: string, files: File[]) => {
    const { data, error } = await addComment(b.goal_sheet_id, text, kpi, null, files)
    if (error) { toast.error(errorText(error)); return false }
    onDone(data!)
    return true
  }
  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <div className="min-h-0 flex-1 overflow-y-auto px-8 py-4">
        <CommentList gsId={b.goal_sheet_id} items={items} open={open} onDone={onDone} chip={chip} empty={empty} />
        <div ref={end} />
      </div>
      <div className="border-t bg-popover px-8 py-4">
        {open
          ? <CommentComposer label={kpi ? `Comment của ${kpi}` : 'Comment chung'} placeholder="Viết comment…" hint={hint} onSend={send} />
          : <p role="status" className="flex items-center gap-2 text-sm text-muted-foreground"><Lock aria-hidden className="size-4 shrink-0" />{b.blocked.comment ?? 'Bạn chỉ xem comment của goal sheet này.'}</p>}
      </div>
    </div>
  )
}
