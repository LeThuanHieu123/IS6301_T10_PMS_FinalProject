export type DivergingRow = { key: string; label: string; sub?: string; down: number; up: number }

type Props = { label: string; rows: DivergingRow[]; downLabel: string; upLabel: string }

/** Two-sided bars from one centre line (dataviz diverging form): left = people moved down a level (Rose), right = people moved
 *  up (Indigo), a neutral grey midline. Both counts are printed beside their bar, so colour is never the only signal. */
export default function DivergingBars({ label, rows, downLabel, upLabel }: Props) {
  if (!rows.length) return <p className="text-sm text-muted-foreground">Chưa có dữ liệu</p>
  const top = Math.max(1, ...rows.flatMap((r) => [r.down, r.up]))
  const bar = (n: number) => `${(n / top) * 100}%`
  return (
    <div className="space-y-3">
      <ul aria-hidden className="flex flex-wrap gap-x-6 gap-y-1 text-sm">
        <li className="inline-flex items-center gap-2"><span className="size-3 rounded-sm bg-chart-3" />{downLabel}</li>
        <li className="inline-flex items-center gap-2"><span className="size-3 rounded-sm bg-chart-1" />{upLabel}</li>
      </ul>
      <ul aria-label={label} className="space-y-2.5">
        {rows.map((r) => (
          <li key={r.key} aria-label={`${r.label}: ${downLabel} ${r.down}, ${upLabel} ${r.up}`}
            className="grid grid-cols-[minmax(7rem,12rem)_minmax(0,1fr)_minmax(0,1fr)] items-center gap-x-3">
            <div className="min-w-0">
              <div className="truncate text-sm font-medium" title={r.label}>{r.label}</div>
              {r.sub && <div className="truncate text-xs text-muted-foreground" title={r.sub}>{r.sub}</div>}
            </div>
            <div className="flex items-center justify-end gap-2 border-r-2 border-muted-foreground/40 pr-1">
              <span className="text-sm font-semibold tabular-nums">{r.down}</span>
              <span className="h-4 rounded-l-sm bg-chart-3" style={{ width: bar(r.down) }} />
            </div>
            <div className="flex items-center gap-2 pl-0.5">
              <span className="h-4 rounded-r-sm bg-chart-1" style={{ width: bar(r.up) }} />
              <span className="text-sm font-semibold tabular-nums">{r.up}</span>
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}
