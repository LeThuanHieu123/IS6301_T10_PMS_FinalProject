import { ChevronRight } from 'lucide-react'
import { FOCUS_RING } from '@/lib/focus'

export type Crumb = { label: string; onClick?: () => void }

/** Breadcrumb, e.g. "Organization Chart › đơn vị › department" on 7.1 (CR-002); every level except the last can be
 *  clicked to go back. Links are Rose (CR-008: 6.0 : 1 on white); the last level is plain text. */
export default function Breadcrumb({ items }: { items: Crumb[] }) {
  return (
    <nav aria-label="Breadcrumb" className="flex flex-wrap items-center gap-1 text-sm">
      {items.map((c, i) => (
        <span key={i} className="flex items-center gap-1">
          {i > 0 && <ChevronRight className="size-4 text-muted-foreground" />}
          {c.onClick && i < items.length - 1
            ? <button type="button" className={`inline-flex min-h-6 items-center rounded-sm font-medium text-primary hover:underline ${FOCUS_RING}`} onClick={c.onClick}>{c.label}</button>
            : <span className={i === items.length - 1 ? 'text-muted-foreground' : 'font-medium text-foreground'}>{c.label}</span>}
        </span>
      ))}
    </nav>
  )
}
