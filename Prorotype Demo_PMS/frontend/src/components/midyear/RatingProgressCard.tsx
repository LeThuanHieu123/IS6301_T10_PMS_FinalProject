import StatCard from '@/components/ds/StatCard'

type Props = {
  done: number                     // KPI of the side being rated that have a level (backend counts)
  total: number
  boxes: number                    // boxes of Tổng kết of that side already saved with text
  boxTotal: number
}

/** The figure of a card with its unit beside it, small and grey: "0 / 8 KPI". */
function Figure({ figure, unit }: { figure: string; unit: string }) {
  return <>{figure} <span className="text-sm font-normal tracking-normal text-muted-foreground">{unit}</span></>
}

/** "Tiến độ đánh giá" at the top of the Mid-Year / Year-End block, across the whole block (decision 0031 B1; F3 moved
 *  Comment and Submit to the page title row): what the Submit of the side being rated still needs, as two number cards
 *  side by side like the cards of menu 2.2, 3, 4 (CR-032 B1): the KPI rated, and the boxes of Tổng kết (required, decision
 *  0031 B2). No bar here, so the block does not look like the frame of steps above it. Only the side that may be edited
 *  sees it; the counts come from what the backend stored. */
export default function RatingProgressCard({ done, total, boxes, boxTotal }: Props) {
  const left = total - done
  const empty = boxTotal - boxes
  return (
    <section aria-label="Tiến độ đánh giá" className="grid w-full gap-4 sm:grid-cols-2">
      <StatCard label="KPI đã đánh giá" value={<Figure figure={`${done} / ${total}`} unit="KPI" />}
        hint={left > 0 ? `Còn ${left} KPI chưa đánh giá` : 'Đã đánh giá đủ KPI'} />
      <StatCard label="Nhận xét tổng kết" value={<Figure figure={`${boxes} / ${boxTotal}`} unit="nhận xét" />}
        hint={empty > 0 ? `Còn ${empty} nhận xét bắt buộc chưa điền` : 'Đã điền đủ Nhận xét tổng kết'} />
    </section>
  )
}
