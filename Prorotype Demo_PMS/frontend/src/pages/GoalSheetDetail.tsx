import { useMemo, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router'
import { useQueryClient } from '@tanstack/react-query'
import { CalendarPlus, Send, UserRoundCog } from 'lucide-react'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { type GoalDetail, submitGoals, useGoalSheet } from '@/data/goals'
import { fmt } from '@/lib/format'
import { FOCUS_RING } from '@/lib/focus'
import { stampText } from '@/lib/stamps'
import { withCycle } from '@/lib/useCycleParam'
import ConfirmBox from '@/components/ds/ConfirmBox'
import FieldList from '@/components/ds/FieldList'
import GoalHistory from '@/components/goal/GoalHistory'
import GoalLines from '@/components/goal/GoalLines'
import MidYearPanel from '@/components/midyear/MidYearPanel'
import { ResultBadge } from '@/components/goal/GoalTable'
import ReassignDrawer from '@/components/goal/ReassignDrawer'
import ExtendDrawer from '@/components/yearend/ExtendDrawer'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

/** The line under the header: re-applied (hạn Submit lại, red once passed, BR-39.4 / BR-39.8) or an Exception (why, and
 *  what happens next, BR-14). */
function Notice({ g }: { g: GoalDetail }) {
  if (g.status === 'Exception') {
    return <p role="status" className="rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-3 text-sm">{g.exception_note}</p>
  }
  if (g.reapplied_at && g.status === 'Assigned') {
    return (
      <p role="status" className={`rounded-lg border px-4 py-3 text-sm ${g.overdue ? 'border-destructive/30 bg-destructive/5 text-destructive' : 'border-tertiary/30 bg-tertiary/5'}`}>
        Goal sheet được áp lại ngày {fmt(g.reapplied_at)} theo {g.source_version}: {g.changed_count} mục có thay đổi (New / Old ở tab Mục tiêu).
        {g.resubmit_due && ` Submit lại trước ${fmt(g.resubmit_due)}${g.overdue ? ' (đã quá hạn)' : ''}.`}
      </p>
    )
  }
  return null
}

/** Menu 3, one goal sheet (layout T, brief INC-05 screen 2): ← , name, status badge, meta (code | chu kỳ | bản lúc giao |
 *  cập nhật), buttons from the backend: Submit mục tiêu for the employee himself (off with the reason until every rubric
 *  was opened, BR-15.1), Giao lại template for a goal sheet "trùng template" (PM-16). Tabs in this order for every role
 *  (CR-032 B2): Mục tiêu → Thông tin → Mid-Year → Year-End → History; the page opens on Mục tiêu, except a link with
 *  ?tab=mid-year / ?tab=year-end (menu 4 opens Year-End, CR-032 B3). An Exception has no Mid-Year, no Year-End.
 *  Tab Mid-Year (INC-6): ratings read only here, comments for everybody in scope (Campus HR, Corporate HR comment here,
 *  PM-20); the employee rates in menu 6, the person rating in menu 5. Tab Year-End (INC-7a): the employee's Year-End
 *  self rating read only (from his Submit for others); button Gia hạn tự đánh giá (PM-23). The icon button "Xem hạn
 *  Mid-Year" / "Xem hạn Year-End" (when its notice bar is closed) sits at the right of the row of tabs, never on a line of
 *  its own (CR-033, decision 0035 B1); Comment stays in the block (standard section 12). */
export default function GoalSheetDetail() {
  const { id = '' } = useParams()
  const [params] = useSearchParams()
  const q = useGoalSheet(id)
  const qc = useQueryClient()
  const [confirm, setConfirm] = useState(false)
  const [reassign, setReassign] = useState(false)
  const [extend, setExtend] = useState(false)
  const [tabAside, setTabAside] = useState<HTMLElement | null>(null)
  const slots = useMemo(() => ({ actions: null, nextToSwitch: tabAside }), [tabAside])    // stable for the memo'd header
  if (q.isLoading) return <Skeleton className="h-96 w-full" />
  if (q.isError || !q.data) return <p className="text-sm text-destructive">Không mở được goal sheet {id}: {errorText(q.error)}</p>
  const g = q.data
  const can = (a: string) => g.allowed_actions.includes(a)
  const showSubmit = can('submit') || (g.owner && g.status === 'Assigned' && !!g.blocked.submit)
  const submit = async () => {
    const { error } = await submitGoals(g.goal_sheet_id, g.revision)
    if (error) toast.error(errorText(error))
    else toast.success(`Đã Submit mục tiêu ${g.goal_sheet_id}`)
    setConfirm(false)
    qc.invalidateQueries({ queryKey: ['goal-sheet', g.goal_sheet_id] })
    qc.invalidateQueries({ queryKey: ['goal-sheet-history', g.goal_sheet_id] })
    qc.invalidateQueries({ queryKey: ['goal-sheets'] })
  }
  return (
    <div className="space-y-5">
      <PageHeader title={`Goal sheet: ${g.full_name}`} badge={<StatusBadge entity="Goal Sheet" status={g.status} />} back={withCycle('/goal-setting', g.cycle_code)}
        meta={[g.goal_sheet_id, `${g.cycle_code} (${g.org_code})`, g.source_version, g.updated && `Cập nhật lần cuối ${stampText(g.updated)}`]}
        actions={<>
          {(can('reassign') || g.blocked.reassign) && g.status === 'Exception' && (
            <Button disabled={!can('reassign')} title={g.blocked.reassign} onClick={() => setReassign(true)}><UserRoundCog className="size-4" />Giao lại template</Button>
          )}
          {(can('extend_ye_self') || g.blocked.extend_ye_self) && (
            <Button variant="outline" disabled={!can('extend_ye_self')} title={g.blocked.extend_ye_self} onClick={() => setExtend(true)}><CalendarPlus className="size-4" />Gia hạn tự đánh giá</Button>
          )}
          {showSubmit && <Button disabled={!can('submit')} title={g.blocked.submit} onClick={() => setConfirm(true)}><Send className="size-4" />{g.reapplied_at ? 'Submit lại mục tiêu' : 'Submit mục tiêu'}</Button>}
        </>} />
      <Notice g={g} />
      {showSubmit && !can('submit') && g.blocked.submit && <p role="status" className="text-sm text-muted-foreground">{g.blocked.submit}</p>}
      <Tabs defaultValue={['mid-year', 'year-end'].includes(params.get('tab') ?? '') && g.status !== 'Exception' ? params.get('tab')! : 'goals'}>
        <div className="flex flex-wrap items-center gap-2">
          <TabsList>
            <TabsTrigger value="goals">Mục tiêu</TabsTrigger>
            <TabsTrigger value="info">Thông tin</TabsTrigger>
            {g.status !== 'Exception' && <TabsTrigger value="mid-year">Mid-Year</TabsTrigger>}
            {g.status !== 'Exception' && <TabsTrigger value="year-end">Year-End</TabsTrigger>}
            <TabsTrigger value="history">History</TabsTrigger>
          </TabsList>
          <div ref={setTabAside} data-slot="tab-aside" className="ml-auto flex items-center gap-2" />
        </div>
        <TabsContent value="goals" className="pt-3"><GoalLines g={g} /></TabsContent>
        <TabsContent value="info" className="pt-3">
          <Card><CardContent>
            <FieldList rows={[
              ['Mã goal sheet', <span className="font-mono">{g.goal_sheet_id}</span>],
              ['Nhân viên', `${g.emp_code} · ${g.full_name}`], ['Chức danh', g.designation], ['Campus', g.org_code],
              ['Chu kỳ', `${g.cycle_code} · ${g.cycle_name} (${g.cycle_status})`], ['L1', g.l1],
              ['Template', g.template_code], ['Bản lúc giao', g.source_version],
              ['Kết quả giao', <ResultBadge result={g.assign_result} note={g.exception_note} />],
              ['Hạn nộp mục tiêu', g.goal_due ? fmt(g.goal_due) : null], ['Ngày Submit', g.submitted_at ? fmt(g.submitted_at) : null],
              ['Người Submit', g.submitted_by], ['Ngày áp lại', g.reapplied_at ? fmt(g.reapplied_at) : null],
              ['Hạn Submit lại', g.resubmit_due ? fmt(g.resubmit_due) : null],
              ['Tạo', stampText(g.created)], ['Cập nhật lần cuối', stampText(g.updated)],
            ]} />
          </CardContent></Card>
        </TabsContent>
        {g.status !== 'Exception' && (
          <TabsContent value="mid-year" className="space-y-3 pt-3">
            {(g.owner || g.relation === 'Direct report') && (
              <p className="text-sm text-muted-foreground">
                {g.owner ? 'Bạn tự đánh giá ở ' : 'Bạn đánh giá ở '}
                <Link to={g.owner ? `/my-review?cycle=${g.cycle_code}` : `/team-review/${g.goal_sheet_id}`}
                  className={`rounded-sm font-medium text-primary underline-offset-4 hover:underline ${FOCUS_RING}`}>{g.owner ? 'menu 6' : 'menu 5'}</Link>; ở đây chỉ xem và comment.
              </p>
            )}
            <MidYearPanel gsId={g.goal_sheet_id} place="view" slots={slots} />
          </TabsContent>
        )}
        {g.status !== 'Exception' && (
          <TabsContent value="year-end" className="space-y-3 pt-3">
            {g.owner && <p className="text-sm text-muted-foreground">Bạn tự đánh giá Year-End ở{' '}
              <Link to={`/my-review?cycle=${g.cycle_code}`} className={`rounded-sm font-medium text-primary underline-offset-4 hover:underline ${FOCUS_RING}`}>menu 6</Link>; ở đây chỉ xem.</p>}
            <MidYearPanel gsId={g.goal_sheet_id} place="view" slots={slots} phase="YE" />
          </TabsContent>
        )}
        <TabsContent value="history" className="pt-3"><GoalHistory id={g.goal_sheet_id} /></TabsContent>
      </Tabs>
      <ConfirmBox open={confirm} onClose={() => setConfirm(false)} onConfirm={submit} confirm={g.reapplied_at ? 'Submit lại' : 'Submit'}
        title={`${g.reapplied_at ? 'Submit lại' : 'Submit'} mục tiêu ${g.cycle_code}?`}
        text={`Bạn xác nhận đã xem ${g.kpi_count} KPI, trọng số và rubric của từng KPI. Sau khi Submit, mục tiêu chỉ đổi khi campus áp lại bản template mới trong cửa sổ điều chỉnh.`} />
      <ReassignDrawer id={reassign ? g.goal_sheet_id : null} onClose={() => setReassign(false)} />
      <ExtendDrawer id={extend ? g.goal_sheet_id : null} onClose={() => setExtend(false)} />
    </div>
  )
}
