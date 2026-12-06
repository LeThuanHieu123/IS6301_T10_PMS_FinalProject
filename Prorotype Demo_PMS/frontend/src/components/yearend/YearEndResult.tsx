import { useEffect, useRef } from 'react'
import type { MidYear } from '@/data/midyear'
import { finalOf, scoreOf } from '@/data/yearend'
import FinalRatingCard from '@/components/yearend/FinalRatingCard'
import ScoreTotals, { type Total } from '@/components/yearend/ScoreTotals'
import YearEndKraTable from '@/components/yearend/YearEndKraTable'

/** "20" / "33.5": a weight of the policy as the backend keeps it. */
const w = (v: number) => String(Number(v.toFixed(2)))

/** The total cards the reader may see: the L1 and HR the three scores once the L1 submitted (VIS-4); the employee after
 *  publish his self total and L1 total only (decision 0034 C3; never the score before normalization, Q-04). */
function totals(b: MidYear): Total[] {
  const s = scoreOf(b)
  if (s) return [
    { label: 'Tự đánh giá tổng', value: s.self_total, level: s.self_level },
    { label: 'L1 đánh giá tổng', value: s.l1_total, level: s.l1_level },
    { label: `Trước chuẩn hóa (${w(s.self_weight)} : ${w(s.l1_weight)})`, value: s.total, level: s.level, strong: true },
  ]
  const f = finalOf(b)
  if (!f || f.missing || f.self_total == null || f.l1_total == null) return []
  return [
    { label: 'Tự đánh giá tổng', value: f.self_total, level: b.result.self_level },
    { label: 'L1 đánh giá tổng', value: f.l1_total, level: b.result.l1_level },
  ]
}

type Props = { b: MidYear; jump?: boolean; onJumped?: () => void }

/** Tab Tổng kết, Year-End (CR-031, decision 0034 B4): one block "Kết quả Year-End" read in the order it is computed: the
 *  table by KRA (score and level in each cell), the total cards joined by arrows with the rounding line, then the final
 *  rating at the end. Who sees what is the backend's (score, final, result). `jump`: the step "Công bố" asked to show it. */
export default function YearEndResult({ b, jump, onJumped }: Props) {
  const ref = useRef<HTMLElement>(null)
  useEffect(() => {
    if (!jump) return
    ref.current?.scrollIntoView({ block: 'start' })
    ref.current?.focus({ preventScroll: true })
    onJumped?.()
  }, [jump, onJumped])
  const cards = totals(b)
  return (
    <section ref={ref} tabIndex={-1} id="ket-qua-year-end" aria-label="Kết quả Year-End" className="scroll-mt-4 space-y-3 outline-none">
      <h3 className="text-base font-semibold">Kết quả Year-End</h3>
      <YearEndKraTable b={b} />
      {cards.length > 0 && <ScoreTotals items={cards} />}
      {scoreOf(b) && <p className="text-sm text-muted-foreground">Điểm tổng cộng từ số lẻ, không từ điểm KRA đã làm tròn; mức = điểm làm tròn half-up (7.49 → 2B, 7.50 → 2A).</p>}
      <FinalRatingCard b={b} />
    </section>
  )
}
