import { type ReactNode, useId } from 'react'
import { ChevronDown } from 'lucide-react'
import { FOCUS_RING } from '@/lib/focus'

type Props = {
  title: string
  /** What stands next to the title while the frame is closed (the name of the KRA): a closed frame still says what it holds. */
  hint?: string
  open: boolean
  onToggle: () => void
  children: ReactNode
}

/** A framed block that opens and closes (CR-026 mục F, sample UI 3): a border, round corners, a button over the whole head
 *  with a chevron, `aria-expanded`. Open or closed is held by the page, so it can survive a change of record. */
export default function CollapseFrame({ title, hint, open, onToggle, children }: Props) {
  const id = useId()
  return (
    <section className="rounded-xl border bg-card">
      <h3>
        <button type="button" aria-expanded={open} aria-controls={id} onClick={onToggle}
          className={`flex w-full items-center justify-between gap-3 rounded-xl px-6 py-5 text-left ${FOCUS_RING}`}>
          <span className="flex min-w-0 items-baseline gap-3">
            <span className="text-base font-semibold">{title}</span>
            {!open && hint && <span className="truncate text-sm text-muted-foreground">{hint}</span>}
          </span>
          <ChevronDown aria-hidden className={`size-5 shrink-0 text-muted-foreground transition-transform ${open ? 'rotate-180' : ''}`} />
        </button>
      </h3>
      {open && <div id={id} className="space-y-5 border-t px-6 pt-5 pb-6">{children}</div>}
    </section>
  )
}
