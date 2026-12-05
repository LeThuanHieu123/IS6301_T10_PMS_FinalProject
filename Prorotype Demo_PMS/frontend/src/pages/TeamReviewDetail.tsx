import { useState } from 'react'
import { useParams, useSearchParams } from 'react-router'
import { errorText } from '@/data/api'
import { useMidYear } from '@/data/midyear'
import { withCycle } from '@/lib/useCycleParam'
import MidYearPanel from '@/components/midyear/MidYearPanel'
import ReviewPhases from '@/components/midyear/ReviewPhases'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Skeleton } from '@/components/ui/skeleton'

const YEAR_END_STAGES = ['Year-End', 'Normalization', 'Published', 'Closed']

/** Menu 5, one person (brief INC-06 screen 2, brief INC-07 "INC-7b" screen 1): ←, "Đánh giá: <tên>", status, meta with
 *  "Làm thay cho …" when the reader acts for an L1 who left (BR-45.2, BR-45.3); tabs Mid-Year (the employee's self rating once
 *  submitted, the L1 rating, files, comments) and Year-End (the self rating once submitted or the 5B, the L1 rating, files,
 *  Tổng kết, the score after Submit, the talk with HR). The tab Year-End opens first once the cycle reached Year-End, or with
 *  ?tab=year-end. Comment and Submit of the Mid-Year block sit right of the title (decision 0031 F3). */
export default function TeamReviewDetail() {
  const { id = '' } = useParams()
  const [params, setParams] = useSearchParams()
  const q = useMidYear(id)
  const [actions, setActions] = useState<HTMLElement | null>(null)
  if (q.isLoading) return <Skeleton className="h-96 w-full" />
  if (q.isError || !q.data) return <p className="text-sm text-destructive">Không mở được {id}: {errorText(q.error)}</p>
  const b = q.data
  const asked = params.get('tab')
  const tab = asked === 'mid-year' || asked === 'year-end' ? asked : YEAR_END_STAGES.includes(b.cycle_status) ? 'year-end' : 'mid-year'
  return (
    <div className="space-y-5">
      <PageHeader title={`Đánh giá: ${b.full_name}`} badge={<StatusBadge entity="Goal Sheet" status={b.status} />} back={withCycle('/team-review', b.cycle_code)}
        meta={[b.goal_sheet_id, `${b.cycle_code} (${b.org_code})`, b.designation,
          b.rater?.acting_for && `Làm thay cho ${b.rater.acting_for.full_name}`]}
        actions={<div ref={setActions} data-slot="header-actions" className="contents" />} />
      <ReviewPhases gsId={b.goal_sheet_id} place="rater" actions={actions} value={tab}
        onValueChange={(v) => setParams({ tab: v }, { replace: true })}
        yearEnd={<MidYearPanel gsId={b.goal_sheet_id} place="rater" phase="YE" />} />
    </div>
  )
}
