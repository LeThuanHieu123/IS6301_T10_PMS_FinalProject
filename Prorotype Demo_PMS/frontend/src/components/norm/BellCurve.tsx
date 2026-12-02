import { CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import type { LevelRow } from '@/data/normalization'

type Props = { rows: LevelRow[]; preview?: boolean }

/** Bell curve of the pool (sample UI "Bell Curve Report"; BR-27.1): x = 5B … 1A, y = % of people; Ideal = standard share of
 *  the guideline, Actual = Year-End Rating, Post Norm = Normalized Rating (or the preview being tried). The numbers of each
 *  point are the level cards under the chart (standard section 6 D: every chart has its numbers). */
export default function BellCurve({ rows, preview }: Props) {
  const data = [...rows].reverse().map((r) => ({
    level: r.level_code,
    Ideal: Math.round(Number(r.standard_share) * 1000) / 10,
    Actual: Math.round(Number(r.share) * 1000) / 10,
    'Post Norm': Math.round(Number(r.post_share) * 1000) / 10,
  }))
  return (
    <section aria-label="Bell curve của pool" className="rounded-xl border bg-card p-5 shadow-xs">
      <div className="mb-3 flex items-baseline justify-between gap-3">
        <h2 className="text-base font-semibold">Bell curve</h2>
        <span className="text-xs text-muted-foreground">{preview ? 'Post Norm đang là bản xem trước (chưa lưu)' : '% số người ở từng mức'}</span>
      </div>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 8, right: 16, bottom: 0, left: -12 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" />
            <XAxis dataKey="level" tick={{ fontSize: 12 }} stroke="var(--muted-foreground)" />
            <YAxis unit="%" tick={{ fontSize: 12 }} stroke="var(--muted-foreground)" allowDecimals={false} />
            <Tooltip formatter={(v) => `${v}%`} />
            <Legend wrapperStyle={{ fontSize: 13 }} />
            <Line type="monotone" dataKey="Ideal" stroke="var(--chart-1)" strokeWidth={2} dot={{ r: 3 }} />
            <Line type="monotone" dataKey="Actual" stroke="var(--chart-2)" strokeWidth={2} dot={{ r: 3 }} />
            <Line type="monotone" dataKey="Post Norm" stroke="var(--chart-3)" strokeWidth={2} strokeDasharray={preview ? '6 4' : undefined} dot={{ r: 3 }} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </section>
  )
}
