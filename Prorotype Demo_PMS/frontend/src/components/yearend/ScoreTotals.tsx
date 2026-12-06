import { Fragment } from 'react'
import { ArrowRight } from 'lucide-react'
import LevelChip from '@/components/midyear/LevelChip'

export type Total = { label: string; value: number; level: string | null; strong?: boolean }

/** The total scores read in the order they are computed (CR-031, decision 0034 B4.2): Tự đánh giá tổng → L1 đánh giá tổng
 *  → Trước chuẩn hóa (Self : L1 of the policy), joined by arrows; the last card stands out (light Rose, like the CR-030
 *  score card). On a narrow block the cards stack and the arrows turn down. Numbers and levels come from the backend. */
export default function ScoreTotals({ items }: { items: Total[] }) {
  return (
    <div role="group" aria-label="Điểm tổng" className="flex flex-col items-stretch gap-2 lg:flex-row lg:items-center">
      {items.map((t, i) => (
        <Fragment key={t.label}>
          {i > 0 && <ArrowRight aria-hidden className="size-5 shrink-0 rotate-90 self-center text-muted-foreground lg:rotate-0" />}
          <dl className={`min-w-0 flex-1 rounded-xl px-4 py-3 ${t.strong ? 'border-2 border-primary/40 bg-primary/5' : 'border bg-card'}`}>
            <dt className="text-sm text-muted-foreground">{t.label}</dt>
            <dd className="mt-1 flex items-center gap-2 text-lg font-semibold tabular-nums">{t.value.toFixed(4)}<LevelChip code={t.level} /></dd>
          </dl>
        </Fragment>
      ))}
    </div>
  )
}
