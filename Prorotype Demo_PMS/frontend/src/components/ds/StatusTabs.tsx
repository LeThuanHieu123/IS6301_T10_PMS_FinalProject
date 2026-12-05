import type { ReactNode } from 'react'
import { FOCUS_RING } from '@/lib/focus'
import { statusLabel } from '@/lib/status'
import CountBadge from './CountBadge'

/** count: the badge after the name (none when left out); mark: a small sign after it (e.g. the red dot of Tổng kết). */
export type StatusTab = { value: string; label: string; count?: number; mark?: ReactNode }
type Props = { label: string; items: StatusTab[]; value: string; onChange: (v: string) => void; className?: string }

/** The secondary tab row (CR-013, standard section 6): name, count in a badge, Rose underline under the chosen tab, one line
 *  under the whole row. At the top of a list panel for records with a status life cycle (2.2, 8.1, 8.2, accounts of 8.3;
 *  "Tất cả" first, '' = Tất cả) and the Tất cả / Academic / Non-Academic row of menu 3; also the tabs KPI / Tổng kết of the
 *  Mid-Year block (decision 0031 F1). className: the side padding (px-4 inside a list panel, the default; px-0 in a page). */
export default function StatusTabs({ label, items, value, onChange, className = 'px-4' }: Props) {
  return (
    <div role="tablist" aria-label={label} className={`flex flex-wrap gap-x-6 border-b ${className}`}>
      {items.map((t) => {
        const on = t.value === value
        return (
          <button key={t.value || 'all'} type="button" role="tab" aria-selected={on} onClick={() => onChange(t.value)}
            className={`-mb-px inline-flex h-12 items-center gap-2 border-b-2 text-sm font-medium transition-colors ${FOCUS_RING} ${
              on ? 'border-primary text-primary' : 'border-transparent text-muted-foreground hover:text-foreground'}`}>
            {t.label}
            {t.count !== undefined && <CountBadge n={t.count} tone={on ? 'active' : 'plain'} />}
            {t.mark}
          </button>
        )
      })}
    </div>
  )
}

/** Tabs "Tất cả" + one per status, counted on the rows. */
export function statusTabs<T>(rows: T[], statuses: readonly string[], of: (r: T) => string): StatusTab[] {
  return [{ value: '', label: 'Tất cả', count: rows.length }, ...statuses.map((s) => ({ value: s, label: statusLabel(s), count: rows.filter((r) => of(r) === s).length }))]
}
