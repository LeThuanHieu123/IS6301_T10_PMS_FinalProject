import type { MidYear } from '@/data/midyear'
import { phaseOf } from '@/data/yearend'
import LevelResultCard from '@/components/rating/LevelResultCard'
import LevelResultTable from '@/components/rating/LevelResultTable'
import YearEndResults from '@/components/yearend/YearEndResults'

/** "Kết quả Mid-Year" at the end of the tab Tổng kết (BR-47.4; decision 0032, CR-029): one row per KRA with the level of each
 *  side and of both, then the block with the level of the whole goal sheet. Same formula as Year-End with the Self : L1 of
 *  the policy fixed into the cycle, computed by the backend (`result`); which side shows follows BR-36.7 / BR-47.3.
 *  Reference only: it never goes into the Year-End score or the final rating (BR-33.2). The Year-End block still shows the
 *  table of PR #3 (`YearEndResults`) until the INC-7 alignment. */
export default function ResultsTable({ b }: { b: MidYear }) {
  if (phaseOf(b) === 'YE') return <YearEndResults b={b} />
  return (
    <section aria-label="Kết quả Mid-Year" className="space-y-3">
      <h3 className="text-base font-semibold">Kết quả Mid-Year</h3>
      <LevelResultTable r={b.result} caption="Kết quả Mid-Year theo KRA" />
      <LevelResultCard r={b.result} title="Mức tổng Mid-Year" note="Chỉ để tham khảo, không tính vào final rating" />
    </section>
  )
}
