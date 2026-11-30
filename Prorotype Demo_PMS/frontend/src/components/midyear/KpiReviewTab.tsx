import type { Draft } from '@/data/useSideDraft'
import type { MidYear, MyKpi, MyKra, Side } from '@/data/midyear'
import KpiFrame from '@/components/midyear/KpiFrame'
import KraFrame from '@/components/midyear/KraFrame'

type Props = {
  b: MidYear; kra: MyKra; k: MyKpi; editing: Side | null; edit: Draft | null; error?: string
  canFile: boolean; kraOpen: boolean; kpiOpen: boolean; onKra: () => void; onKpi: () => void
  onDone: (b: MidYear) => void; onRubric: () => void
  onAchievement: (v: string) => void; onLevel: (v: string) => void; onNote: (v: string) => void
}

/** Tab "Đánh giá" of the KPI drawer (decision 0027 B6, decision 0028 B2, CR-026 mục F): two framed blocks that open and close,
 *  the KRA (closed at first) and the KPI (open at first) with the rating of both sides inside it. Which frame is open is held
 *  by the drawer, so it stays while "Trước" / "Sau" move to another KPI. */
export default function KpiReviewTab({ kra, kraOpen, kpiOpen, onKra, onKpi, ...rest }: Props) {
  return (
    <div className="space-y-6">
      <KraFrame kra={kra} open={kraOpen} onToggle={onKra} />
      <KpiFrame {...rest} open={kpiOpen} onToggle={onKpi} />
    </div>
  )
}
