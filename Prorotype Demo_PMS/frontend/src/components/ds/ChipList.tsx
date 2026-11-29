type Props = { items: string[]; max?: number }

/** Several values in one cell (designations, campuses) as chips; past `max` one "+N" chip whose tooltip lists the rest.
 *  In a `DataTable` cell the chips stay on one line ("C01 C02 +2", CR-016 mục 3: `data-chips`); elsewhere they wrap.
 *  No value = "—" (decision 0018 B6). */
export default function ChipList({ items, max = 2 }: Props) {
  if (items.length === 0) return <span className="text-muted-foreground">—</span>
  const rest = items.slice(max)
  const chip = 'inline-flex h-6 max-w-full items-center truncate rounded-full bg-muted px-2.5 text-xs font-medium'
  return (
    <div data-chips className="flex flex-wrap gap-1.5">
      {items.slice(0, max).map((x) => <span key={x} className={chip} title={x}>{x}</span>)}
      {rest.length > 0 && <span className={`${chip} text-muted-foreground`} title={rest.join(', ')}>+{rest.length}</span>}
    </div>
  )
}
