import { useState } from 'react'
import type { Reactions, ReactionKind } from '@/data/midyear'
import { FOCUS_RING } from '@/lib/focus'
import { REACTION_BY_KEY, REACTIONS } from '@/lib/reactions'
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/popover'

/** The "Cảm xúc" button of a comment: opens the five icons (BR-16.6); the one in use is marked, clicking it again takes
 *  it back (the page sends null), clicking another changes it. */
export function ReactionPicker({ mine, onPick }: { mine: ReactionKind | null; onPick: (k: ReactionKind | null) => void }) {
  const [open, setOpen] = useState(false)
  const pick = (k: ReactionKind) => { setOpen(false); onPick(mine === k ? null : k) }
  const now = mine ? REACTION_BY_KEY[mine] : null
  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <button type="button" aria-haspopup="true" className={`rounded-sm text-xs font-semibold hover:underline ${mine ? 'text-primary' : 'text-muted-foreground'} ${FOCUS_RING}`}>
          {now ? now.label : 'Cảm xúc'}
        </button>
      </PopoverTrigger>
      <PopoverContent align="start" className="w-auto flex-row gap-1 rounded-full p-1.5" aria-label="Chọn cảm xúc">
        {REACTIONS.map((r) => (
          <button key={r.key} type="button" aria-label={r.label} aria-pressed={mine === r.key} title={r.label} onClick={() => pick(r.key)}
            className={`grid size-9 place-items-center rounded-full text-xl transition-transform hover:scale-125 ${mine === r.key ? 'bg-primary/10' : ''} ${FOCUS_RING}`}>
            <span aria-hidden>{r.icon}</span>
          </button>
        ))}
      </PopoverContent>
    </Popover>
  )
}

/** The corner of the bubble: the (up to) 3 most used icons and the total; click lists who gave what. Nothing when nobody did. */
export function ReactionSummary({ data }: { data: Reactions }) {
  const total = data.people.length
  if (total === 0) return null
  const top = REACTIONS.filter((r) => data.counts[r.key] > 0).sort((a, b) => data.counts[b.key] - data.counts[a.key]).slice(0, 3)
  return (
    <Popover>
      <PopoverTrigger asChild>
        <button type="button" aria-label={`${total} cảm xúc: xem ai đã thả`}
          className={`absolute -bottom-3 right-2 inline-flex h-6 items-center gap-1 rounded-full border bg-card px-1.5 text-xs shadow-xs ${FOCUS_RING}`}>
          {top.map((r) => <span key={r.key} aria-hidden>{r.icon}</span>)}<span className="font-medium tabular-nums">{total}</span>
        </button>
      </PopoverTrigger>
      <PopoverContent align="end" aria-label="Ai đã thả cảm xúc">
        <ul className="space-y-1.5">
          {data.people.map((p, i) => (
            <li key={`${p.name}-${i}`} className="flex items-center gap-2">
              <span aria-hidden>{REACTION_BY_KEY[p.reaction as ReactionKind]?.icon}</span>
              <span className="font-medium">{p.name}</span>
              <span className="ml-auto text-xs text-muted-foreground">{REACTION_BY_KEY[p.reaction as ReactionKind]?.label}</span>
            </li>
          ))}
        </ul>
      </PopoverContent>
    </Popover>
  )
}
