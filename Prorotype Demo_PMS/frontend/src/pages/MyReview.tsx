import { useState } from 'react'
import { SearchX } from 'lucide-react'
import { errorText } from '@/data/api'
import { useMyAppraisal, useMidYear } from '@/data/midyear'
import { useCycleParam } from '@/lib/useCycleParam'
import CycleSelect from '@/components/ds/CycleSelect'
import EmptyState from '@/components/ds/EmptyState'
import MidYearPanel from '@/components/midyear/MidYearPanel'
import ReviewPhases from '@/components/midyear/ReviewPhases'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Skeleton } from '@/components/ui/skeleton'

const YEAR_END_STAGES = ['Year-End', 'Normalization', 'Published', 'Closed']

/** Menu 6 My Appraisal Rating & Review (brief INC-06 screen 1, brief INC-07 "INC-7a"; Menu_Structure dòng 6): the reader's own
 *  goal sheet of the chosen cycle (top right, on the URL), tabs Mid-Year (self rating, the L1 rating once submitted, comments)
 *  and Year-End (INC-7a: self rating Year-End, files, Tổng kết; the L1 part shows after publish). The tab Year-End opens first
 *  once the cycle reached Year-End. A cycle of an earlier year is read only. Comment and Submit of the Mid-Year block sit in the title
 *  row, after the cycle picker (decision 0031 F3). */
export default function MyReview() {
  const [cycle, setCycle] = useCycleParam()
  const list = useMyAppraisal(cycle)
  const id = list.data?.goal_sheet_id ?? null
  const head = useMidYear(id)
  const b = head.data
  const [actions, setActions] = useState<HTMLElement | null>(null)
  const [tab, setTab] = useState<string | null>(null)
  const shown = tab ?? (b && YEAR_END_STAGES.includes(b.cycle_status) ? 'year-end' : 'mid-year')
  return (
    <div className="space-y-5">
      <PageHeader title="My Appraisal Rating & Review" badge={b && <StatusBadge entity="Goal Sheet" status={b.status} />}
        meta={b ? [b.goal_sheet_id, `${b.cycle_code} (${b.org_code})`, b.l1 && `L1: ${b.l1}`] : undefined}
        description="Tự đánh giá của bạn theo chu kỳ. Mid-Year chỉ để định hướng; final rating chỉ lấy từ Year-End."
        actions={<>
          {list.data && <CycleSelect cycles={list.data.cycles} value={list.data.cycle} onChange={(v) => { setTab(null); setCycle(v) }} />}
          <div ref={setActions} data-slot="header-actions" className="contents" />
        </>} />
      {list.isLoading && <Skeleton className="h-96 w-full" />}
      {list.isError && <p className="text-sm text-destructive">Không tải được: {errorText(list.error)}</p>}
      {list.isSuccess && !id && <EmptyState icon={SearchX} title="Bạn chưa có goal sheet trong chu kỳ này" text="Goal sheet được giao khi Campus HR bấm Apply template ở menu 2.2." />}
      {id && (
        <ReviewPhases gsId={id} place="self" actions={actions} value={shown} onValueChange={setTab}
          yearEnd={<MidYearPanel gsId={id} place="self" phase="YE" />} />
      )}
    </div>
  )
}
