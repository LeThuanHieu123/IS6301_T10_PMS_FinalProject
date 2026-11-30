import { type ReactNode, useState } from 'react'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { addComment, reactTo, type CommentOut, type MidYear, type ReactionKind } from '@/data/midyear'
import CommentThread, { type ThreadCtx } from '@/components/midyear/CommentThread'

type Props = {
  gsId: string
  items: CommentOut[]                              // root comments with their replies (nested, tier by tier), oldest first
  open: boolean                                    // comments are open: reactions, "Trả lời" and the reply box show only then
  onDone: (b: MidYear) => void
  chip?: (c: CommentOut) => ReactNode              // a mark above a root comment (the KPI, in the list of all comments)
  empty?: string
}

/** The talk as a list (docx 4.7, decision 0027 B8, CR-026 mục H): each root comment with its replies under it, up to three
 *  tiers (BR-16.5; `CommentThread` draws them). This holds what is shared by all of them: which comment the reply box is open
 *  under, which long chains were unfolded, and the calls to the backend: reacting and replying show the block it answers with. */
export default function CommentList({ gsId, items, open, onDone, chip, empty = 'Chưa có comment nào.' }: Props) {
  const [target, setTarget] = useState<CommentOut | null>(null)
  const [unfolded, setUnfolded] = useState<Set<number>>(new Set())
  const react = async (id: number, kind: ReactionKind | null) => {
    const { data, error } = await reactTo(id, kind)
    if (error) toast.error(errorText(error))
    else if (data) onDone(data)
  }
  const send = async (text: string, files: File[]) => {
    if (!target) return false
    const { data, error } = await addComment(gsId, text, target.kpi_code, target.id, files)
    if (error) { toast.error(errorText(error)); return false }
    setTarget(null)
    onDone(data!)
    return true
  }
  if (items.length === 0) return <p className="py-6 text-center text-sm text-muted-foreground">{empty}</p>
  const ctx: ThreadCtx = {
    open, target: target && { id: target.id, author: target.author }, unfolded, onReact: react, onAsk: setTarget, onSend: send,
    onCancel: () => setTarget(null), onUnfold: (id) => setUnfolded(new Set(unfolded).add(id)),
  }
  return (
    <ol className="space-y-5" aria-label="Comment">
      {items.map((c, i) => <CommentThread key={c.id} c={c} last={i === items.length - 1} ctx={ctx} top={chip?.(c)} />)}
    </ol>
  )
}
