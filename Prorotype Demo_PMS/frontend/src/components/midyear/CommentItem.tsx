import { FOCUS_RING } from '@/lib/focus'
import { initials } from '@/lib/format'
import { fmtAt } from '@/lib/stamps'
import type { CommentOut, ReactionKind } from '@/data/midyear'
import CommentFiles from '@/components/midyear/CommentFiles'
import { ReactionPicker, ReactionSummary } from '@/components/midyear/ReactionBar'
import { Avatar, AvatarFallback } from '@/components/ui/avatar'

type Props = {
  c: CommentOut
  open: boolean                                    // comments are open (BR-16.4): the buttons show only then
  line: boolean                                    // it has replies under it (or the box for one): the line goes down from its avatar
  onReact: (k: ReactionKind | null) => void
  onReply?: () => void
}

/** One comment or reply as in a social app (decision 0027 B8, CR-026 mục H, sample UI 10): round avatar with 2 letters; in the
 *  grey bubble (the writer's own in a light Rose one) first line the name (bold) and the role, the time at the right edge; under
 *  it "trả lời <tên>" for a reply to a tier-3 reply, the text, the files (small pictures, chips) and the reactions in the corner;
 *  under the bubble "Cảm xúc" and "Trả lời". The 2 px line from the avatar down to its replies is drawn here; the curve into
 *  each reply is drawn by the reply (CommentThread). No edit, no delete (BR-16.5). */
export default function CommentItem({ c, open, line, onReact, onReply }: Props) {
  const talk = c.reactions.people.length > 0
  return (
    <div className="flex gap-2.5">
      <div className="flex flex-col items-center">
        <Avatar aria-hidden className="mt-0.5">
          <AvatarFallback className="bg-secondary text-xs font-semibold text-secondary-foreground">{initials(c.author)}</AvatarFallback>
        </Avatar>
        {line && <span aria-hidden className="mt-1 w-0.5 flex-1 bg-border" />}
      </div>
      <div className="min-w-0 flex-1">
        <div className={`relative rounded-2xl px-4 py-3 ${c.mine ? 'bg-primary/5' : 'bg-muted'} ${talk ? 'mb-3' : ''}`}>
          <div className="flex flex-wrap items-baseline gap-x-2">
            <span className="text-sm font-semibold">{c.author}</span>
            <span className="text-xs text-muted-foreground">{c.role}</span>
            {c.acting_for && <span className="text-xs text-muted-foreground">Làm thay cho {c.acting_for}</span>}
            <span className="ml-auto text-xs text-muted-foreground tabular-nums">{fmtAt(c.at)}</span>
          </div>
          {c.reply_to_name && <p className="mt-1.5 text-xs text-muted-foreground">trả lời {c.reply_to_name}</p>}
          {c.content && <p className="mt-1.5 text-sm break-words whitespace-pre-wrap">{c.content}</p>}
          <CommentFiles files={c.attachments} />
          <ReactionSummary data={c.reactions} />
        </div>
        <div className="mt-1.5 flex items-center gap-3 pl-3 text-xs text-muted-foreground">
          {open && <ReactionPicker mine={c.reactions.mine as ReactionKind | null} onPick={onReact} />}
          {open && onReply && (
            <button type="button" onClick={onReply} aria-label={`Trả lời ${c.author}`}
              className={`rounded-sm font-semibold hover:underline ${FOCUS_RING}`}>Trả lời</button>
          )}
        </div>
      </div>
    </div>
  )
}
