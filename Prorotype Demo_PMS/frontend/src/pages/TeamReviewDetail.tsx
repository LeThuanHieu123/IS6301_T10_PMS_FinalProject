import { useState } from 'react'
import { useParams } from 'react-router'
import { CalendarClock } from 'lucide-react'
import { errorText } from '@/data/api'
import { useMidYear } from '@/data/midyear'
import { fmt } from '@/lib/format'
import { withCycle } from '@/lib/useCycleParam'
import EmptyState from '@/components/ds/EmptyState'
import ReviewPhases from '@/components/midyear/ReviewPhases'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Skeleton } from '@/components/ui/skeleton'

/** Menu 5, one person (brief INC-06 screen 2): ←, "Đánh giá: <tên>", status, meta with "Làm thay cho …" when the reader
 *  acts for an L1 who left (BR-45.2); tabs Mid-Year (the employee's self rating once submitted, the L1 rating, files,
 *  comments) and Year-End (INC-7). Comment and Submit of the Mid-Year block sit right of the title (decision 0031 F3). */
export default function TeamReviewDetail() {
  const { id = '' } = useParams()
  const q = useMidYear(id)
  const [actions, setActions] = useState<HTMLElement | null>(null)
  if (q.isLoading) return <Skeleton className="h-96 w-full" />
  if (q.isError || !q.data) return <p className="text-sm text-destructive">Không mở được {id}: {errorText(q.error)}</p>
  const b = q.data
  return (
    <div className="space-y-5">
      <PageHeader title={`Đánh giá: ${b.full_name}`} badge={<StatusBadge entity="Goal Sheet" status={b.status} />} back={withCycle('/team-review', b.cycle_code)}
        meta={[b.goal_sheet_id, `${b.cycle_code} (${b.org_code})`, b.designation,
          b.rater?.acting_for && `Làm thay cho ${b.rater.acting_for.full_name}`]}
        actions={<div ref={setActions} data-slot="header-actions" className="contents" />} />
      <ReviewPhases gsId={b.goal_sheet_id} place="rater" actions={actions} yearEnd={
        <EmptyState icon={CalendarClock} title="L1 đánh giá Year-End" text={`Mở từ ngày mở Year-End của ${b.cycle_code} (sau khi Mid-Year đóng ${fmt(b.dates.close)}).`} />} />
    </div>
  )
}
