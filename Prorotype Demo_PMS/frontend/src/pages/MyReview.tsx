import { CalendarClock, SearchX } from 'lucide-react'
import { errorText } from '@/data/api'
import { useMyAppraisal, useMidYear } from '@/data/midyear'
import { fmt } from '@/lib/format'
import { useCycleParam } from '@/lib/useCycleParam'
import CycleSelect from '@/components/ds/CycleSelect'
import EmptyState from '@/components/ds/EmptyState'
import MidYearPanel from '@/components/midyear/MidYearPanel'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

/** Menu 6 My Appraisal Rating & Review (brief INC-06 screen 1; Menu_Structure dòng 6): the reader's own goal sheet of the
 *  chosen cycle (top right, on the URL), tabs Mid-Year (self rating, the L1 rating once submitted, comments) and
 *  Year-End (INC-7). A cycle of an earlier year is read only. */
export default function MyReview() {
  const [cycle, setCycle] = useCycleParam()
  const list = useMyAppraisal(cycle)
  const id = list.data?.goal_sheet_id ?? null
  const head = useMidYear(id)
  const b = head.data
  return (
    <div className="space-y-5">
      <PageHeader title="My Appraisal Rating & Review" badge={b && <StatusBadge entity="Goal Sheet" status={b.status} />}
        meta={b ? [b.goal_sheet_id, `${b.cycle_code} (${b.org_code})`, b.l1 && `L1: ${b.l1}`] : undefined}
        description="Tự đánh giá của bạn theo chu kỳ. Mid-Year chỉ để định hướng, không tính vào final rating."
        actions={list.data && <CycleSelect cycles={list.data.cycles} value={list.data.cycle} onChange={setCycle} />} />
      {list.isLoading && <Skeleton className="h-96 w-full" />}
      {list.isError && <p className="text-sm text-destructive">Không tải được: {errorText(list.error)}</p>}
      {list.isSuccess && !id && <EmptyState icon={SearchX} title="Bạn chưa có goal sheet trong chu kỳ này" text="Goal sheet được giao khi Campus HR bấm Apply template ở menu 2.2." />}
      {id && (
        <Tabs defaultValue="mid-year">
          <TabsList>
            <TabsTrigger value="mid-year">Mid-Year</TabsTrigger>
            <TabsTrigger value="year-end">Year-End</TabsTrigger>
          </TabsList>
          <TabsContent value="mid-year" className="pt-3"><MidYearPanel gsId={id} place="self" /></TabsContent>
          <TabsContent value="year-end" className="pt-3">
            <EmptyState icon={CalendarClock} title="Tự đánh giá Year-End"
              text={b ? `Mở từ ngày mở Year-End của ${b.cycle_code} (sau khi Mid-Year đóng ${fmt(b.dates.close)}).` : undefined} />
          </TabsContent>
        </Tabs>
      )}
    </div>
  )
}
