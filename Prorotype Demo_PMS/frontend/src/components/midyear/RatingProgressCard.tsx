import ReviewProgress from '@/components/midyear/ReviewProgress'

type Props = {
  done: number                     // KPI of the side being rated that have a level (backend counts)
  total: number
  boxes: number                    // boxes of Tổng kết of that side already saved with text
  boxTotal: number
}

function Part({ label, figure, unit, fill, hint }: { label: string; figure: string; unit: string; fill: number; hint: string }) {
  return (
    <div className="min-w-0 space-y-2">
      <div className="text-sm text-muted-foreground">{label}</div>
      <p className="flex items-baseline gap-2"><span className="text-2xl leading-none font-semibold text-tertiary tabular-nums">{figure}</span>
        <span className="text-sm text-muted-foreground">{unit}</span></p>
      <ReviewProgress bare fill={fill} progress={fill} label={label} valueText={`${figure} ${unit}`} />
      <p className="text-sm text-muted-foreground">{hint}</p>
    </div>
  )
}

/** "Tiến độ đánh giá" at the top of the Mid-Year block, across the whole block (decision 0031 B1; F3 moved Comment and Submit
 *  to the page title row): what the Submit of the side being rated still needs, in two parts side by side,
 *  each a figure in Indigo, a bar and one line of hint: the KPI rated, and the boxes of Tổng kết (required, decision 0031 B2).
 *  Only the side that may be edited sees it; the counts come from what the backend stored. */
export default function RatingProgressCard({ done, total, boxes, boxTotal }: Props) {
  const left = total - done
  const empty = boxTotal - boxes
  return (
    <section aria-label="Tiến độ đánh giá" className="grid w-full gap-x-8 gap-y-5 rounded-xl border bg-card px-5 py-4 sm:grid-cols-[3fr_2fr] sm:divide-x">
      <div className="sm:pr-8">
        <Part label="KPI đã đánh giá" figure={`${done} / ${total}`} unit="KPI" fill={total ? (done / total) * 100 : 0}
          hint={left > 0 ? `Còn ${left} KPI chưa đánh giá` : 'Đã đánh giá đủ KPI'} />
      </div>
      <Part label="Tổng kết đã điền" figure={`${boxes} / ${boxTotal}`} unit="ô" fill={boxTotal ? (boxes / boxTotal) * 100 : 0}
        hint={empty > 0 ? `Còn ${empty} ô bắt buộc chưa điền` : 'Đã điền đủ Tổng kết'} />
    </section>
  )
}
