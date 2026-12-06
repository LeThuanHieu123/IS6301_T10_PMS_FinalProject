import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import type { LevelRow } from '@/data/normalization'
import { prefersReducedMotion } from '@/lib/motion'
import { LINE } from '@/lib/norm'

type Props = { rows: LevelRow[]; preview?: boolean; published?: boolean }
type Key = 'ideal' | 'actual' | 'final'

const COLOR: Record<Key, string> = { ideal: 'var(--chart-1)', actual: 'var(--chart-2)', final: 'var(--chart-3)' }
const ORDER: Key[] = ['ideal', 'actual', 'final']                     // legend and tooltip always in this order
const pct = (share: string) => Math.round(Number(share) * 1000) / 10
const vi = (n: number) => String(n).replace('.', ',')
const DRAW_MS = 900                                                   // drawing of the lines (CR-034 B10)

/** Bell curve of the campus (sample UI "Bell Curve Report"; BR-27.1; CR-033, decision 0035 B6): x = 5B … 1A, y = % of people;
 *  three lines with the names of the level cards: Ideal (Standard) = guideline, Actual (Pre Norm) = Year-End Rating, Final
 *  (Post Norm) = Normalized Rating (the rating before for nobody normalized yet, or the preview being tried), always drawn.
 *  Where two lines meet, the one that matters is on top: before publish Actual (drawn last), after publish Final. Legend
 *  outside the chart (14 px, wide gaps), axis 13 px; the tooltip gives whole people and the %. The numbers of each point
 *  are the level cards under the chart (standard section 6 D). The lines draw themselves smoothly (~0,9 s, ease-out) on
 *  load and when the numbers change (CR-034, decision 0036 B10), not when the computer asks for reduced motion. */
export default function BellCurve({ rows, preview, published }: Props) {
  const animate = !prefersReducedMotion()
  const data = [...rows].reverse().map((r) => ({
    level: r.level_code, ideal: pct(r.standard_share), actual: pct(r.share), final: pct(r.post_share),
    n: { ideal: r.expected_people, actual: r.count, final: r.post_count },
  }))
  const drawn: Key[] = published ? ['ideal', 'actual', 'final'] : ['ideal', 'final', 'actual']     // last = on top
  return (
    <section aria-label="Bell curve của campus" data-draw-ms={animate ? DRAW_MS : 0} className="rounded-xl border bg-card p-5 shadow-xs">
      <div className="flex flex-wrap items-baseline justify-between gap-x-6 gap-y-2">
        <h2 className="text-base font-semibold">Bell curve</h2>
        <span className="text-sm text-muted-foreground">{preview ? `${LINE.final} đang là bản xem trước` : '% nhân viên ở từng mức'}</span>
      </div>
      <ul aria-label="Chú thích" className="mt-3 flex flex-wrap gap-x-8 gap-y-2 text-sm">
        {ORDER.map((k) => (
          <li key={k} className="inline-flex items-center gap-2">
            <svg aria-hidden width="28" height="10" className="shrink-0">
              <line x1="1" y1="5" x2="27" y2="5" stroke={COLOR[k]} strokeWidth="3" strokeDasharray={k === 'final' && preview ? '6 4' : undefined} />
              <circle cx="14" cy="5" r="3.5" fill={COLOR[k]} />
            </svg>
            {LINE[k]}
          </li>
        ))}
      </ul>
      <div className="mt-4 h-72">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 8, right: 16, bottom: 4, left: -8 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
            <XAxis dataKey="level" tick={{ fontSize: 13 }} tickMargin={8} stroke="var(--muted-foreground)" />
            <YAxis unit="%" tick={{ fontSize: 13 }} tickMargin={4} stroke="var(--muted-foreground)" allowDecimals={false} />
            <Tooltip itemSorter={(i) => ORDER.indexOf(i.dataKey as Key)}
              formatter={(v, _name, item) => [`${item.payload.n[item.dataKey as Key]} nhân viên (${vi(Number(v))}%)`, LINE[item.dataKey as Key]]} />
            {drawn.map((k) => (
              <Line key={k} type="monotone" dataKey={k} name={LINE[k]} stroke={COLOR[k]} strokeWidth={k === 'ideal' ? 2 : 2.5}
                strokeDasharray={k === 'final' && preview ? '6 4' : undefined} dot={{ r: 3.5 }} activeDot={{ r: 5 }}
                isAnimationActive={animate} animationDuration={DRAW_MS} animationEasing="ease-out" />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
    </section>
  )
}
