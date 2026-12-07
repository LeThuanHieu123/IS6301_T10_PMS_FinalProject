export type BarItem = {
  key: string
  label: string
  sub?: string                // second line under the name (code, campus)
  value: number | null        // length of the bar; null = no data (no bar, "—")
  text: string                // the number printed at the end of the row, e.g. "89,47%" or "4"
  detail?: string             // small grey words after the number, e.g. "40/43 nhân viên"
}

type Props = {
  label: string               // name of the list for screen readers (the block title)
  items: BarItem[]
  max?: number                // full length (100 for a share); default the largest value
  empty?: string
}

/** Bars on one baseline, one per row (dataviz "meter list" / ranked bars): name on the left, an 8 px Indigo bar on a light
 *  track of the same hue, the figure on the right in text colour. One series, so no legend; the numbers are printed, so the
 *  bar is decoration for the eye and hidden from screen readers. Used for the progress steps, late groups, rating gaps,
 *  KRA weights and scores. */
export default function BarList({ label, items, max, empty = 'Chưa có dữ liệu' }: Props) {
  if (!items.length) return <p className="text-sm text-muted-foreground">{empty}</p>
  const top = max ?? Math.max(...items.map((i) => i.value ?? 0), 0)
  return (
    <ul aria-label={label} className="space-y-3">
      {items.map((item) => {
        const width = top > 0 && item.value !== null ? Math.max(0, Math.min(100, (item.value / top) * 100)) : 0
        return (
          <li key={item.key} className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-4 gap-y-1.5 sm:grid-cols-[minmax(9rem,14rem)_minmax(0,1fr)_auto]">
            <div className="min-w-0">
              <div className="truncate text-sm font-medium" title={item.label}>{item.label}</div>
              {item.sub && <div className="truncate text-xs text-muted-foreground">{item.sub}</div>}
            </div>
            <div aria-hidden className="order-last col-span-2 h-2 rounded-full bg-tertiary/10 sm:order-none sm:col-span-1">
              {width > 0 && <div className="h-2 rounded-full bg-tertiary" style={{ width: `${width}%` }} />}
            </div>
            <div className="text-right text-sm whitespace-nowrap">
              <span className="font-semibold tabular-nums">{item.text}</span>
              {item.detail && <span className="ml-1.5 text-xs text-muted-foreground">{item.detail}</span>}
            </div>
          </li>
        )
      })}
    </ul>
  )
}
