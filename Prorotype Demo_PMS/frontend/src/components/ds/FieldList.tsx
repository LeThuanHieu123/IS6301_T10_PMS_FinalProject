import type { ReactNode } from 'react'

/** Read-only fields as label – value pairs (standard section 9, CR-014 mục 4), like the "Information" block of the
 *  sample UI: the titles in a fixed grey column on the left, the values in ink and one size bigger on the right; several
 *  values go in as chips (ChipList). `narrow` for a side panel (7.1 person panel). Read-only data is shown as text, never as a disabled input. */
export default function FieldList({ rows, narrow }: { rows: [string, ReactNode][]; narrow?: boolean }) {
  return (
    <dl className={`grid items-baseline ${narrow ? 'grid-cols-[8.75rem_1fr] gap-x-3 gap-y-2.5' : 'grid-cols-[13rem_1fr] gap-x-6 gap-y-4'}`}>
      {rows.map(([k, v]) => [
        <dt key={`${k}-k`} className="text-sm text-muted-foreground">{k}</dt>,
        <dd key={`${k}-v`} className="min-w-0 text-value text-foreground">{v ?? '—'}</dd>,
      ])}
    </dl>
  )
}
