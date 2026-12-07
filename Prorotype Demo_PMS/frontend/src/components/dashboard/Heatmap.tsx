export type HeatRow = { key: string; label: string; sub?: string; values: (number | null)[] }

type Props = {
  label: string               // caption read by screen readers (the block title)
  corner: string              // header of the name column, e.g. "Campus"
  columns: string[]
  rows: HeatRow[]
  format: (n: number) => string
  max?: number                // top of the scale (100 for a share); default the largest value
  scale?: [string, string]    // words at both ends of the legend
}

// Sequential ramp (dataviz: one hue, light → dark): Indigo mixed into the card at 5 steps. The value is always printed in
// the cell, so the colour only helps the eye find the high and low spots. Ink on the 3 light steps (≥ 7.7 : 1), white on
// the 2 dark ones (≥ 4.7 : 1).
const STEPS = [8, 22, 40, 70, 90]
const shade = (step: number) => `color-mix(in oklab, var(--chart-1) ${STEPS[step]}%, var(--card))`

function stepOf(value: number, max: number) {
  if (max <= 0 || value <= 0) return 0
  return Math.min(STEPS.length - 1, Math.ceil((value / max) * (STEPS.length - 1)))
}

/** Grid of numbers coloured by size (heatmap): rows = campus, phòng ban, L1 or KPI; columns = steps, levels or campuses.
 *  It is a real table (caption, row and column headers), so it is its own table view; empty cells show "—". */
export default function Heatmap({ label, corner, columns, rows, format, max, scale = ['Thấp', 'Cao'] }: Props) {
  if (!rows.length) return <p className="text-sm text-muted-foreground">Chưa có dữ liệu</p>
  const top = max ?? Math.max(0, ...rows.flatMap((r) => r.values.map((v) => v ?? 0)))
  return (
    <div className="space-y-3">
      <div className="overflow-x-auto">
        <table className="w-full border-separate border-spacing-0.5 text-sm">
          <caption className="sr-only">{label}</caption>
          <thead>
            <tr>
              <th scope="col" className="min-w-32 px-2 py-2 text-left text-xs font-medium text-muted-foreground">{corner}</th>
              {columns.map((c) => (
                <th key={c} scope="col" className="min-w-20 px-2 py-2 text-center align-bottom text-xs font-medium text-muted-foreground">{c}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.key}>
                <th scope="row" className="px-2 py-1.5 text-left font-medium">
                  <div className="max-w-56 truncate" title={row.label}>{row.label}</div>
                  {row.sub && <div className="max-w-56 truncate text-xs font-normal text-muted-foreground">{row.sub}</div>}
                </th>
                {row.values.map((v, i) => {
                  if (v === null) return <td key={i} className="rounded-md bg-muted px-2 py-2.5 text-center text-muted-foreground">—</td>
                  const step = stepOf(v, top)
                  return (
                    <td key={i} style={{ background: shade(step) }}
                      className={`rounded-md px-2 py-2.5 text-center font-medium tabular-nums ${step >= 3 ? 'text-white' : 'text-foreground'}`}>
                      {format(v)}
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div aria-hidden className="flex items-center gap-2 text-xs text-muted-foreground">
        <span>{scale[0]}</span>
        {STEPS.map((_, i) => <span key={i} className="h-3 w-6 rounded-sm" style={{ background: shade(i) }} />)}
        <span>{scale[1]}</span>
      </div>
    </div>
  )
}
