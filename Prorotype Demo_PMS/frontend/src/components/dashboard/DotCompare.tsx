import { numText } from '@/lib/dashboardData'
import { score4 } from '@/lib/norm'

export type DotRow = { key: string; label: string; sub?: string; value: number | null; ref: number | null }

type Props = { label: string; rows: DotRow[]; valueLabel: string; refLabel: string }

/** One shared score axis per row (dataviz dot plot): the Indigo dot is the average Year-End score the L1 gave, the grey
 *  tick the average of the campus (D6). Both numbers are printed on the right; the axis runs from the lowest to the highest
 *  score in the list, so small gaps stay visible without pretending the scale starts at 0. */
export default function DotCompare({ label, rows, valueLabel, refLabel }: Props) {
  const all = rows.flatMap((r) => [r.value, r.ref]).filter((v): v is number => v !== null)
  if (!rows.length || !all.length) return <p className="text-sm text-muted-foreground">Chưa có dữ liệu</p>
  const lo = Math.floor(Math.min(...all) * 2) / 2
  const hi = Math.ceil(Math.max(...all) * 2) / 2
  const at = (v: number) => `${hi === lo ? 50 : ((v - lo) / (hi - lo)) * 100}%`
  return (
    <div className="space-y-3">
      <ul aria-hidden className="flex flex-wrap gap-x-6 gap-y-1 text-sm">
        <li className="inline-flex items-center gap-2"><span className="size-3 rounded-full bg-chart-1 ring-2 ring-card" />{valueLabel}</li>
        <li className="inline-flex items-center gap-2"><span className="h-4 w-0.5 bg-foreground/60" />{refLabel}</li>
      </ul>
      <ul aria-label={label} className="space-y-3">
        {rows.map((r) => (
          <li key={r.key} className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-4 gap-y-1.5 sm:grid-cols-[minmax(9rem,14rem)_minmax(0,1fr)_auto]">
            <div className="min-w-0">
              <div className="truncate text-sm font-medium" title={r.label}>{r.label}</div>
              {r.sub && <div className="truncate text-xs text-muted-foreground">{r.sub}</div>}
            </div>
            <div aria-hidden className="relative order-last col-span-2 h-5 sm:order-none sm:col-span-1">
              <span className="absolute inset-x-0 top-1/2 h-px bg-border" />
              {r.ref !== null && <span className="absolute top-0.5 h-4 w-0.5 -translate-x-1/2 bg-foreground/60" style={{ left: at(r.ref) }} />}
              {r.value !== null && (
                <span className="absolute top-1/2 size-3 -translate-x-1/2 -translate-y-1/2 rounded-full bg-chart-1 ring-2 ring-card" style={{ left: at(r.value) }} />
              )}
            </div>
            <div className="text-right text-sm whitespace-nowrap">
              <span className="font-semibold tabular-nums">{r.value === null ? '—' : score4(String(r.value))}</span>
              <span className="ml-1.5 text-xs text-muted-foreground">campus {r.ref === null ? '—' : score4(String(r.ref))}</span>
            </div>
          </li>
        ))}
      </ul>
      <p className="text-xs text-muted-foreground">Trục điểm từ {numText(lo)} đến {numText(hi)}.</p>
    </div>
  )
}
