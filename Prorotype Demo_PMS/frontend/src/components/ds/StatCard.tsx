import type { ReactNode } from 'react'
import { TriangleAlert } from 'lucide-react'
import { FOCUS_RING } from '@/lib/focus'

type Props = {
  label: string; value: ReactNode; hint?: ReactNode
  tone?: 'danger'                  // a rare case worth seeing (decision 0024 B4): red number and sign, same tone as its badge
  active?: boolean; onClick?: () => void   // filter card (FilterCards): pressed = the list shows this card only
}

/** Number card of dashboards, summaries and list filters (template D, INC-9; decision 0024 B3): label, big number in the
 *  tertiary colour (Indigo), one line of context. The number always comes from the backend; never a made-up figure.
 *  With onClick it is a toggle button: the card in use has a Rose frame and a light Rose ground. */
export default function StatCard({ label, value, hint, tone, active, onClick }: Props) {
  const body = (
    <>
      <div className="flex items-center gap-1.5 text-sm text-muted-foreground">
        {tone === 'danger' && <TriangleAlert aria-hidden className="size-4 shrink-0 text-destructive" />}
        {label}
      </div>
      <div className={`mt-1 text-3xl font-bold tracking-tight tabular-nums ${tone === 'danger' ? 'text-destructive' : 'text-tertiary'}`}>{value}</div>
      {hint && <div className="mt-1 text-xs text-muted-foreground">{hint}</div>}
    </>
  )
  if (!onClick) return <div className="rounded-xl border bg-card p-4 shadow-xs">{body}</div>
  return (
    <button type="button" aria-pressed={!!active} onClick={onClick}
      className={`rounded-xl border p-4 text-left shadow-xs transition-colors ${FOCUS_RING} ${
        active ? 'border-primary bg-primary/5 ring-1 ring-primary/30' : 'bg-card hover:border-primary/40 hover:bg-accent/40'}`}>
      {body}
    </button>
  )
}
