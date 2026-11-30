import { useParams } from 'react-router'
import { CalendarClock } from 'lucide-react'
import { errorText } from '@/data/api'
import { useMidYear } from '@/data/midyear'
import { fmt } from '@/lib/format'
import { withCycle } from '@/lib/useCycleParam'
import EmptyState from '@/components/ds/EmptyState'
import MidYearPanel from '@/components/midyear/MidYearPanel'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

/** Menu 5, one person (brief INC-06 screen 2): ←, "Đánh giá: <tên>", status, meta with "Làm thay cho …" when the reader
 *  acts for an L1 who left (BR-45.2); tabs Mid-Year (the employee's self rating once submitted, the L1 rating, files,
 *  comments) and Year-End (INC-7). */
export default function TeamReviewDetail() {
  const { id = '' } = useParams()
  const q = useMidYear(id)
  if (q.isLoading) return <Skeleton className="h-96 w-full" />
  if (q.isError || !q.data) return <p className="text-sm text-destructive">Không mở được {id}: {errorText(q.error)}</p>
  const b = q.data
  return (
    <div className="space-y-5">
      <PageHeader title={`Đánh giá: ${b.full_name}`} badge={<StatusBadge entity="Goal Sheet" status={b.status} />} back={withCycle('/team-review', b.cycle_code)}
        meta={[b.goal_sheet_id, `${b.cycle_code} (${b.org_code})`, b.designation,
          b.rater?.acting_for && `Làm thay cho ${b.rater.acting_for.full_name}`]} />
      <Tabs defaultValue="mid-year">
        <TabsList>
          <TabsTrigger value="mid-year">Mid-Year</TabsTrigger>
          <TabsTrigger value="year-end">Year-End</TabsTrigger>
        </TabsList>
        <TabsContent value="mid-year" className="pt-3"><MidYearPanel gsId={b.goal_sheet_id} place="rater" /></TabsContent>
        <TabsContent value="year-end" className="pt-3">
          <EmptyState icon={CalendarClock} title="L1 đánh giá Year-End" text={`Mở từ ngày mở Year-End của ${b.cycle_code} (sau khi Mid-Year đóng ${fmt(b.dates.close)}).`} />
        </TabsContent>
      </Tabs>
    </div>
  )
}
