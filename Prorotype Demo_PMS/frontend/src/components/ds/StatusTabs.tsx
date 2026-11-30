import { FOCUS_RING } from '@/lib/focus'
import { statusLabel } from '@/lib/status'
import CountBadge from './CountBadge'

export type StatusTab = { value: string; label: string; count: number }
type Props = { label: string; items: StatusTab[]; value: string; onChange: (v: string) => void }

/** Status tabs at the top of a list panel (CR-013, standard section 6), "Tất cả" first, each with its count.
 *  Only for records with a status life cycle (2.2, 8.1, 8.2, accounts of 8.3). '' = Tất cả. */
export default function StatusTabs({ label, items, value, onChange }: Props) {
  return (
    <div role="tablist" aria-label={label} className="flex flex-wrap gap-x-6 border-b px-4">
      {items.map((t) => {
        const on = t.value === value
        return (
          <button key={t.value || 'all'} type="button" role="tab" aria-selected={on} onClick={() => onChange(t.value)}
            className={`-mb-px inline-flex h-12 items-center gap-2 border-b-2 text-sm font-medium transition-colors ${FOCUS_RING} ${
              on ? 'border-primary text-primary' : 'border-transparent text-muted-foreground hover:text-foreground'}`}>
            {t.label}
            <CountBadge n={t.count} tone={on ? 'active' : 'plain'} />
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
