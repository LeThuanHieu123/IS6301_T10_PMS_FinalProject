import type { ReactNode } from 'react'
import StatCard from './StatCard'

export type FilterCard = { value: string; label: string; count: number; hint?: ReactNode; tone?: 'danger' }
type Props = { label: string; items: FilterCard[]; value: string; onChange: (v: string) => void }

/** Number cards that filter the list under them (decision 0024 B3; 2.2 and menu 3): the first card ('' = Tất cả) is the
 *  whole list, pressing another card shows only its rows, pressing the card in use again goes back to Tất cả. One row of
 *  cards, then one row of tabs inside the list panel. */
export default function FilterCards({ label, items, value, onChange }: Props) {
  const cols = items.length >= 5 ? 'lg:grid-cols-5' : items.length === 4 ? 'lg:grid-cols-4' : 'lg:grid-cols-3'
  return (
    <div role="group" aria-label={label} className={`grid grid-cols-2 gap-3 sm:grid-cols-3 ${cols}`}>
      {items.map((c) => (
        <StatCard key={c.value || 'all'} label={c.label} value={c.count} hint={c.hint} tone={c.tone}
          active={c.value === value} onClick={() => onChange(c.value === value ? '' : c.value)} />
      ))}
    </div>
  )
}
