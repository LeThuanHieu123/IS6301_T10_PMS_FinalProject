import type { ReactNode } from 'react'
import { Link } from 'react-router'
import StatCard from '@/components/ds/StatCard'
import { FOCUS_RING } from '@/lib/focus'

export type Tile = { label: string; value: ReactNode; hint?: ReactNode; href?: string }

/** A row of number cards (standard 6 D: hàng StatCard, số to Indigo). 4 per row when the row is wide, 3 on half a page, 2 on a
 *  phone: it reads the width of its own box, not of the screen. A card with `href` is a link to the D page
 *  behind the number (AC-d1: bấm thẻ mở trang D), not a pressed button. */
export default function TileRow({ tiles, label }: { tiles: Tile[]; label: string }) {
  if (!tiles.length) return null
  return (
    <div className="@container">
    <ul aria-label={label} className="grid grid-cols-2 gap-3 @lg:grid-cols-3 @3xl:grid-cols-4">
      {tiles.map((t) => (
        <li key={t.label} className="grid">
          {t.href ? (
            <Link to={t.href} className={`grid rounded-xl transition-colors hover:[&>div]:border-primary/40 hover:[&>div]:bg-accent/40 ${FOCUS_RING}`}>
              <StatCard label={t.label} value={t.value} hint={t.hint} />
            </Link>
          ) : <StatCard label={t.label} value={t.value} hint={t.hint} />}
        </li>
      ))}
    </ul>
    </div>
  )
}
