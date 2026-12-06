import type { MidYear } from '@/data/midyear'
import LevelResultCard from '@/components/rating/LevelResultCard'
import LevelResultTable from '@/components/rating/LevelResultTable'

/** "Kết quả Mid-Year" at the end of the tab Tổng kết (BR-47.4; decision 0032, CR-029): one row per KRA with the level of
 *  each side and of both, then the block with the level of the whole goal sheet, reference only (BR-33.2). Computed by the
 *  backend (`result`) with the Self : L1 of the policy fixed into the cycle; which side shows follows BR-36.7. Year-End has
 *  its own block since CR-031 (components/yearend/YearEndResult.tsx). */
export default function ResultsTable({ b }: { b: MidYear }) {
  return (
    <section aria-label="Kết quả Mid-Year" className="space-y-3">
      <h3 className="text-base font-semibold">Kết quả Mid-Year</h3>
      <LevelResultTable r={b.result} caption="Kết quả Mid-Year theo KRA" />
      <LevelResultCard r={b.result} title="Mức tổng Mid-Year" note="Chỉ để tham khảo, không tính vào final rating" />
    </section>
  )
}
