import { useCallback, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { SearchX } from 'lucide-react'
import { toast } from 'sonner'
import { type ApiError, errorText } from '@/data/api'
import { refresh, submitSide, useMidYear, type MidYear, type MyKpi, type Side } from '@/data/midyear'
import { useKpiSave } from '@/data/useKpiSave'
import { useSideDraft } from '@/data/useSideDraft'
import { useSummaryDraft } from '@/data/useSummaryDraft'
import { type Phase, useYearEnd } from '@/data/yearend'
import TalkDrawer from '@/components/yearend/TalkDrawer'
import ConfirmBox from '@/components/ds/ConfirmBox'
import EmptyState from '@/components/ds/EmptyState'
import StatusTabs from '@/components/ds/StatusTabs'
import CommentDrawer from '@/components/midyear/CommentDrawer'
import KpiDrawer, { type DrawerTab } from '@/components/midyear/KpiDrawer'
import KraTable from '@/components/midyear/KraTable'
import ReviewHeader, { type HeaderSlots } from '@/components/midyear/ReviewHeader'
import SummaryTab from '@/components/midyear/SummaryTab'
import RubricGrid from '@/components/template/RubricGrid'
import { Dialog, DialogBody, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Skeleton } from '@/components/ui/skeleton'

/** Where the block is shown: menu 6 rates the employee side, menu 5 the L1 side, menu 3 only reads ratings (comments
 *  are written in all three, PM-20). Which side may really be edited still comes from allowed_actions. */
type Props = { gsId: string; place: 'self' | 'rater' | 'view'; slots?: HeaderSlots; phase?: Phase }

const SIDE: Record<'self' | 'rater', Side> = { self: 'Employee', rater: 'L1' }
const SAVE: Record<Side, string> = { Employee: 'save_self', L1: 'save_l1' }
const SUBMIT_YE: Record<Side, [string, string]> = {
  Employee: ['Submit tự đánh giá Year-End', 'Sau khi Submit, phần tự đánh giá Year-End (các KPI, tab Tổng kết, file) khóa; L1 thấy bản tự đánh giá và file của bạn rồi đánh giá. Mức của L1 và điểm chỉ hiện sau khi công bố.'],
  L1: ['Submit đánh giá Year-End', 'Sau khi Submit, đánh giá Year-End (các KPI, tab Tổng kết, file) khóa và hệ thống tính điểm Year-End trước chuẩn hóa; Campus HR, Corporate HR thấy đánh giá và điểm. Nhân viên chỉ thấy mức L1 sau khi công bố. Trao đổi với HR vẫn mở nhưng không mở lại đánh giá.'],
}
const SUBMIT_TEXT: Record<Side, [string, string]> = {
  Employee: ['Submit tự đánh giá', 'Sau khi Submit, phần tự đánh giá Mid-Year (các KPI và tab Tổng kết) khóa; L1 thấy bản tự đánh giá, file của bạn và đánh giá tiếp. Mid-Year chỉ để định hướng, không tính điểm.'],
  L1: ['Submit đánh giá Mid-Year', 'Sau khi Submit, đánh giá Mid-Year (các KPI và tab Tổng kết) khóa; nhân viên thấy mức, ô Achievement (Manager), nhận xét và file của bạn. Mid-Year chỉ để định hướng, không tính điểm.'],
}

/** The Mid-Year block of a goal sheet, or with phase="YE" its Year-End block (INC-7a / 7b: both sides, no comments; the talk
 *  L1 ↔ HR and the score for who may see them; same `slots` as Mid-Year since CR-030)
 *  (brief INC-06 screen 4; docx 4.7, 4.8; decision 0027, CR-025): the top (steps, dates,
 *  the card "Tiến độ đánh giá"; Comment and Submit in the page title row when the page gives `slots`, decision 0031 F3),
 *  then the secondary tab row "KPI" / "Tổng kết" (the row of menu 3, `StatusTabs`, decision 0031 F1): KRA table → KPI
 *  table (a KPI opens its drawer), and five boxes of each side + the table Kết quả Mid-Year. The drawers of a KPI and of
 *  all comments open over it.
 *  Everything shown and every check comes from the backend; this component only holds what is open and what is typed. */
export default function MidYearPanel({ gsId, place, slots, phase = 'MY' }: Props) {
  const my = useMidYear(phase === 'MY' ? gsId : null)
  const yearEnd = useYearEnd(phase === 'YE' ? gsId : null)
  const q = phase === 'YE' ? yearEnd : my
  const qc = useQueryClient()
  const b = q.data as MidYear | undefined                  // the Year-End block has the same parts (+ phase, ye, score, talk, final)
  const wanted = place === 'view' ? null : SIDE[place]
  const editing = wanted && b && b.allowed_actions.includes(SAVE[wanted]) ? wanted : null
  const d = useSideDraft(b, editing)
  const summary = useSummaryDraft(b, editing)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [tab, setTab] = useState('kpi')
  const [confirm, setConfirm] = useState(false)
  const [busy, setBusy] = useState(false)
  const [rubric, setRubric] = useState<MyKpi | null>(null)
  const [drawer, setDrawer] = useState<{ code: string | null; tab: DrawerTab }>({ code: null, tab: 'review' })
  const [comments, setComments] = useState(false)
  const [talk, setTalk] = useState(false)
  const [jump, setJump] = useState(false)                    // the step "Công bố" asked for "Kết quả Year-End" (CR-031)
  // stable for memo'd parts (CR-028 mục 6): a key typed in the KPI drawer no longer re-renders the tables behind it
  const done = useCallback((x: MidYear) => refresh(qc, x), [qc])
  const openKpi = useCallback((code: string, t: DrawerTab) => { setComments(false); setDrawer({ code, tab: t }) }, [])
  const openComments = useCallback(() => setComments(true), [])
  const closeComments = useCallback(() => setComments(false), [])
  const openKpiComments = useCallback((code: string) => openKpi(code, 'comment'), [openKpi])
  const askSubmit = useCallback(() => setConfirm(true), [])
  const openTalk = useCallback(() => setTalk(true), [])
  const showResults = useCallback(() => { setTab('summary'); setJump(true) }, [])
  const jumped = useCallback(() => setJump(false), [])
  const kpi = useKpiSave(b, editing, d, done, setErrors)
  if (q.isLoading) return <Skeleton className="h-96 w-full" />
  const round = phase === 'YE' ? 'Year-End' : 'Mid-Year'
  const words = (side: Side) => (phase === 'YE' ? SUBMIT_YE[side] : SUBMIT_TEXT[side])
  if (q.isError || !b) return <p className="text-sm text-destructive">Không mở được {round} của {gsId}: {errorText(q.error)}</p>
  if (b.status === 'Exception') return <EmptyState icon={SearchX} title="Goal sheet chưa có mục tiêu" text={b.banner ?? `Goal sheet Exception không có ${round}.`} />
  const saveSummary = async () => {
    if (!summary.dirty) return                               // Lưu is never off (0033 B3); nothing changed: nothing to do
    const saved = await summary.save(b.revision)
    if (saved) { done(saved); toast.success('Đã lưu Tổng kết') }
  }
  const submit = async () => {
    if (!editing) return
    setBusy(true)
    let revision = b.revision
    if (summary.dirty) {                                     // what was typed in Tổng kết and not saved goes in first
      const saved = await summary.save(revision)
      if (!saved) { setBusy(false); setConfirm(false); return }
      done(saved)
      revision = saved.revision
    }
    const { data, error } = await submitSide(b.goal_sheet_id, editing, revision, [], phase)
    setBusy(false)
    setConfirm(false)
    if (error) {                                             // KPI gaps go to the KPI rows, empty boxes under the boxes (decision 0031 B2)
      const fields = (error as ApiError).fields ?? {}
      setErrors(fields)
      summary.showErrors(fields)
      setTab(Object.keys(fields).every((f) => f.startsWith('summary.')) ? 'summary' : 'kpi')
      toast.error(errorText(error))
      return
    }
    setErrors({})
    summary.showErrors({})
    done(data!)
    toast.success(`Đã ${words(editing)[0]}`)
  }
  return (
    <div className="space-y-5">
      <ReviewHeader b={b} wanted={wanted} editing={editing} busy={busy} submitText={wanted ? words(wanted)[0] : ''}
        slots={slots} onComment={openComments} onTalk={openTalk} onSubmit={askSubmit} onResults={showResults} />
      <div className="space-y-4">
        <StatusTabs label={`Nội dung ${round}`} value={tab} onChange={setTab} className="px-0" items={[
          { value: 'kpi', label: 'KPI', count: b.counts.kpis },
          { value: 'summary', label: 'Tổng kết', mark: Object.keys(summary.errors).length > 0 && (
            <span className="size-2 rounded-full bg-destructive"><span className="sr-only">: còn nhận xét bắt buộc chưa điền</span></span>) },
        ]} />
        <div role="tabpanel" aria-label={tab === 'kpi' ? 'KPI' : 'Tổng kết'}>
          {tab === 'kpi'
            ? <KraTable b={b} editing={editing} errors={errors} onOpen={openKpi} />
            : <SummaryTab b={b} editing={editing} draft={summary} onSave={saveSummary} onDone={done} jump={jump} onJumped={jumped} />}
        </div>
      </div>
      <KpiDrawer b={b} code={drawer.code} tab={drawer.tab} editing={editing} draft={d} errors={errors} busy={kpi.busy}
        onTab={(t) => setDrawer({ ...drawer, tab: t })} onGo={(code) => setDrawer({ ...drawer, code })} onClose={() => setDrawer({ ...drawer, code: null })}
        onDone={done} onSave={kpi.save} onRubric={setRubric} />
      {phase === 'MY' && <CommentDrawer b={b} open={comments} onClose={closeComments} onDone={done} onOpenKpi={openKpiComments} />}
      {phase === 'YE' && <TalkDrawer b={b} open={talk} onClose={() => setTalk(false)} onDone={done} />}
      {editing && <ConfirmBox open={confirm} onClose={() => setConfirm(false)} onConfirm={submit} confirm="Submit"
        title={`${words(editing)[0]} ${b.cycle_code}?`} text={words(editing)[1]} />}
      <Dialog open={!!rubric} onOpenChange={(o) => !o && setRubric(null)}>
        <DialogContent className="sm:max-w-4xl">
          {rubric && <>
            <DialogHeader>
              <DialogTitle>Rubric của {rubric.kpi_code} · {rubric.kpi_name}</DialogTitle>
              <DialogDescription>Bản chụp lúc giao goal sheet. {phase === 'YE' ? 'Year-End so với target cả năm, kể cả KPI cộng dồn' : 'Mid-Year của KPI cộng dồn so với mốc giữa năm = 50% target'} (BR-17.5).</DialogDescription>
            </DialogHeader>
            <DialogBody><RubricGrid rubric={rubric.rubric} progressType={rubric.progress_type} unit={rubric.unit} plain /></DialogBody>
          </>}
        </DialogContent>
      </Dialog>
    </div>
  )
}
