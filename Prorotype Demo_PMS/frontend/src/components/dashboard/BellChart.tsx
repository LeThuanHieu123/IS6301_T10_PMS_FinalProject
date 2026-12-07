import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import type { DashboardTable } from '@/data/dashboard'
import { num, numText, pick } from '@/lib/dashboardData'
import { prefersReducedMotion } from '@/lib/motion'
import { LINE } from '@/lib/norm'

type Key = 'ideal' | 'actual' | 'final'

// Colours checked with the dataviz validator (light surface): Emerald ↔ Indigo ↔ Rose pass the colour-blind separation of
// neighbours (ΔE ≥ 13.8). Emerald and Rose are close for red-green blindness, so Ideal is also dashed with hollow dots:
// it is the target line, the two solid lines are the people. Legend order = order of the levels' story (decision 0035 B6).
const STYLE: Record<Key, { color: string; dash?: string; hollow?: boolean }> = {
  ideal: { color: 'var(--chart-2)', dash: '6 4', hollow: true },
  actual: { color: 'var(--chart-1)' },
  final: { color: 'var(--chart-3)' },
}
const ORDER: Key[] = ['ideal', 'actual', 'final']
const COLUMN: Record<Key, string> = { ideal: 'Ideal (Standard) %', actual: 'Actual (Pre Norm) %', final: 'Final (Post Norm) %' }
const COUNT: Partial<Record<Key, string>> = { actual: 'Số nhân viên Actual', final: 'Số nhân viên Final' }

/** Bell curve of one D7 distribution table (BR-27.2, DR-14): x = 5B … 1A as in menu 4, y = % of the people;
 *  straight segments, since the levels are steps and nothing lies between two of them. Ideal (Standard)
 *  is the guideline, Actual (Pre Norm) the Year-End rating, Final (Post Norm) the rating after normalization; Final is only
 *  drawn when the backend sends it (Corporate HR, or after publish). Every point is in the table under the chart. */
export default function BellChart({ table }: { table: DashboardTable }) {
  const animate = !prefersReducedMotion()
  const data = [...table.rows].reverse().map((row) => ({
    level: String(pick(table, row, 'Mức')),
    ...Object.fromEntries(ORDER.map((k) => [k, num(pick(table, row, COLUMN[k]))])),
    n: Object.fromEntries(ORDER.map((k) => [k, COUNT[k] ? num(pick(table, row, COUNT[k]!)) : null])),
  })) as ({ level: string; n: Record<Key, number | null> } & Record<Key, number | null>)[]
  const shown = ORDER.filter((k) => data.some((d) => d[k] !== null))
  return (
    <figure className="space-y-3">
      <ul aria-label={`Chú thích · ${table.title}`} className="flex flex-wrap gap-x-8 gap-y-2 text-sm">
        {shown.map((k) => (
          <li key={k} className="inline-flex items-center gap-2">
            <svg aria-hidden width="28" height="10" className="shrink-0">
              <line x1="1" y1="5" x2="27" y2="5" stroke={STYLE[k].color} strokeWidth="2" strokeDasharray={STYLE[k].dash} />
              <circle cx="14" cy="5" r="3.5" fill={STYLE[k].hollow ? 'var(--card)' : STYLE[k].color} stroke={STYLE[k].color} strokeWidth="2" />
            </svg>
            {LINE[k]}
          </li>
        ))}
      </ul>
      <div className="h-72" role="img" aria-label={`Bell curve ${table.title}: số liệu từng mức ở bảng bên dưới`}>
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 8, right: 16, bottom: 4, left: -8 }}>
            <CartesianGrid stroke="var(--border)" vertical={false} />
            <XAxis dataKey="level" tick={{ fontSize: 13, fill: 'var(--muted-foreground)' }} tickMargin={8} stroke="var(--border)" />
            <YAxis unit="%" tick={{ fontSize: 13, fill: 'var(--muted-foreground)' }} stroke="var(--border)" allowDecimals={false} />
            <Tooltip itemSorter={(i) => ORDER.indexOf(i.dataKey as Key)}
              formatter={(v, _name, item) => {
                const key = item.dataKey as Key
                const count = item.payload.n[key]
                return [count === null ? `${numText(Number(v))}%` : `${count} nhân viên (${numText(Number(v))}%)`, LINE[key]]
              }} />
            {shown.map((k) => (
              <Line key={k} type="linear" dataKey={k} name={LINE[k]} stroke={STYLE[k].color} strokeWidth={2}
                strokeDasharray={STYLE[k].dash} connectNulls
                dot={{ r: 4, strokeWidth: 2, fill: STYLE[k].hollow ? 'var(--card)' : STYLE[k].color }} activeDot={{ r: 5 }}
                isAnimationActive={animate} animationDuration={900} animationEasing="ease-out" />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </figure>
  )
}
