import type { ReactNode } from 'react'
import type { LucideIcon } from 'lucide-react'

/** "Nothing here" block (standard section 8): says why the list is empty and what to do next. */
type Props = { icon: LucideIcon; title: string; text?: ReactNode; action?: ReactNode; bare?: boolean }

/** bare: inside a ListPanel, no frame of its own. */
export default function EmptyState({ icon: Icon, title, text, action, bare }: Props) {
  return (
    <div className={`flex flex-col items-center gap-2 px-6 py-10 text-center ${bare ? '' : 'rounded-xl border border-dashed bg-card'}`}>
      <span aria-hidden className="grid size-10 place-items-center rounded-full bg-brand/10 text-brand"><Icon className="size-5" /></span>
      <div className="font-semibold">{title}</div>
      {text && <p className="max-w-md text-sm text-muted-foreground">{text}</p>}
      {action}
    </div>
  )
}
