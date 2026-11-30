import type { ReactNode } from 'react'
import type { CommentOut, ReactionKind } from '@/data/midyear'
import CommentComposer from '@/components/midyear/CommentComposer'
import CommentItem from '@/components/midyear/CommentItem'

/** Everything a comment of the list needs from the list (CommentList holds it): the open reply box, the folded chains and what
 *  a click does. */
export type ThreadCtx = {
  open: boolean                                    // comments are open: reactions, "Trả lời" and the reply box show only then
  target: { id: number; author: string } | null    // the comment the reply box was opened under
  unfolded: Set<number>
  onReact: (id: number, k: ReactionKind | null) => void
  onAsk: (c: CommentOut) => void
  onCancel: () => void
  onSend: (text: string, files: File[]) => Promise<boolean>
  onUnfold: (id: number) => void
}

const LAST_TIER = 3                                // a comment and three tiers of replies under it (BR-16.5)
const FOLD_FROM = 4                                // from 4 replies on, only the button "Xem n câu trả lời" shows (decision 0027 B8)
const ELBOW = 'relative pt-5 before:absolute before:top-0 before:-left-[25px] before:h-9 before:w-[22px] before:rounded-bl-xl before:border-b-2 before:border-l-2 before:border-border'
const RUN = 'after:absolute after:top-9 after:bottom-0 after:-left-[25px] after:w-0.5 after:bg-border'

/** One reply in the list of the replies of a comment: 20 px of air above, a curve from the 2 px line into its avatar and, when
 *  more replies follow, the line going on down (sample UI 10). The line of the parent runs down its own avatar column. */
function Branch({ last, children }: { last: boolean; children: ReactNode }) {
  return <li className={last ? ELBOW : `${ELBOW} ${RUN}`}>{children}</li>
}

type Props = { c: CommentOut; last: boolean; ctx: ThreadCtx; top?: ReactNode }

/** A comment with its replies, as far down as the tiers go (CR-026 mục H): each tier moves 40 px to the right of its parent.
 *  The reply box opens right under the comment being answered, as one more reply of it; under a tier-3 comment the new
 *  reply stays on tier 3 (BR-16.5), so the box sits at the same indent under it. "Xem n câu trả lời" folds a long chain, tier
 *  by tier. `top` is a mark over a root comment (the KPI, in the list of all comments). */
export default function CommentThread({ c, last, ctx, top }: Props) {
  const asking = ctx.target?.id === c.id
  const inside = asking && c.depth < LAST_TIER             // the box is one more reply of this comment
  const beside = asking && c.depth >= LAST_TIER            // the box is a sibling on tier 3
  const folded = c.replies.length >= FOLD_FROM && !ctx.unfolded.has(c.id)
  const kids = c.replies.length > 0 || inside
  const box = (
    <CommentComposer autoFocus label={`Trả lời ${c.author}`} placeholder={`Trả lời ${c.author}…`} replyingTo={c.author} onCancel={ctx.onCancel} onSend={ctx.onSend} />
  )
  const body = (
    <>
      {top && <div className="mb-2.5">{top}</div>}
      <CommentItem c={c} open={ctx.open} line={kids} onReact={(k) => ctx.onReact(c.id, k)} onReply={() => ctx.onAsk(c)} />
      {beside && <div className="pt-4">{box}</div>}
      {kids && (
        <ul className="ml-10">
          {inside && <Branch last={c.replies.length === 0}>{box}</Branch>}
          {folded
            ? <Branch last>
                <button type="button" onClick={() => ctx.onUnfold(c.id)}
                  className="rounded-sm text-sm font-semibold text-muted-foreground hover:underline focus-visible:outline-2 focus-visible:outline-ring">
                  Xem {c.replies.length} câu trả lời</button>
              </Branch>
            : c.replies.map((r, i) => <CommentThread key={r.id} c={r} last={i === c.replies.length - 1} ctx={ctx} />)}
        </ul>
      )}
    </>
  )
  return c.depth === 0 ? <li>{body}</li> : <Branch last={last}>{body}</Branch>
}
