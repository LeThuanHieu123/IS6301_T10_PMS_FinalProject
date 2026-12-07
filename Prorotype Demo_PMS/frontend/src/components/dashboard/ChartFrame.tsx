import { type ReactNode, useId } from 'react'
import { ArrowUpRight } from 'lucide-react'
import { Link } from 'react-router'
import { FOCUS_RING } from '@/lib/focus'

type Props = {
  title: string
  description?: ReactNode     // one line under the title: what is counted, on which people
  href?: string               // "Mở báo cáo" to the D page the block comes from
  aside?: ReactNode           // a view switch on the right (Campus / Phòng ban / L1)
  children: ReactNode
  className?: string
}

/** One block of the Dashboard (standard 6 D): white card, 16 px title, the chart, then its numbers. Every chart of menu 1
 *  sits in one of these, so the cards, gaps and links look the same on the Overview and on every D page. */
export default function ChartFrame({ title, description, href, aside, children, className = '' }: Props) {
  const id = useId()
  return (
    <section aria-labelledby={id} className={`min-w-0 space-y-4 rounded-xl border bg-card p-5 shadow-xs ${className}`}>
      <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-2">
        <div className="min-w-0 space-y-1">
          <h2 id={id} className="text-base font-semibold">{title}</h2>
          {description && <p className="text-sm text-muted-foreground">{description}</p>}
        </div>
        <div className="flex flex-wrap items-center gap-3">
          {aside}
          {href && (
            <Link to={href} aria-label={`Mở báo cáo · ${title}`}
              className={`inline-flex items-center gap-1 rounded-md text-sm font-medium text-primary hover:underline ${FOCUS_RING}`}>
              Mở báo cáo<ArrowUpRight aria-hidden className="size-4" />
            </Link>
          )}
        </div>
      </div>
      {children}
    </section>
  )
}
