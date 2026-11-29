import { useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { MessageSquare, Save, Send, SearchX, TriangleAlert } from 'lucide-react'
import { toast } from 'sonner'
import { type ApiError, errorText } from '@/data/api'
import { refresh, saveSide, submitSide, useMidYear, type MidYear, type MyKpi, type Side } from '@/data/midyear'
import { useSideDraft } from '@/data/useSideDraft'
import { fmt } from '@/lib/format'
import { fmtAt } from '@/lib/stamps'
import ConfirmBox from '@/components/ds/ConfirmBox'
import EmptyState from '@/components/ds/EmptyState'
import StatCard from '@/components/ds/StatCard'
import CommentThread from '@/components/midyear/CommentThread'
import KpiRating from '@/components/midyear/KpiRating'
import RubricGrid from '@/components/template/RubricGrid'
import { WeightPill } from '@/components/template/TemplateKpiCards'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Skeleton } from '@/components/ui/skeleton'

/** Where the block is shown: menu 6 rates the employee side, menu 5 the L1 side, menu 3 only reads ratings (comments
 *  are written in all three, PM-20). Which side may really be edited still comes from allowed_actions. */
type Props = { gsId: string; place: 'self' | 'rater' | 'view' }

const SIDE: Record<'self' | 'rater', Side> = { self: 'Employee', rater: 'L1' }
const ACT: Record<Side, { save: string; submit: string; file: string }> = {
  Employee: { save: 'save_self', submit: 'submit_self', file: 'file_self' }, L1: { save: 'save_l1', submit: 'submit_l1', file: 'file_l1' },
}
const SUBMIT_TEXT: Record<Side, [string, string]> = {
  Employee: ['Submit tự đánh giá', 'Sau khi Submit, phần tự đánh giá Mid-Year khóa; L1 thấy bản tự đánh giá, file của bạn và chấm tiếp. Mid-Year chỉ để định hướng, không tính điểm.'],
  L1: ['Submit rating Mid-Year', 'Sau khi Submit, rating Mid-Year khóa; nhân viên thấy mức, ô Achievement (Manager), nhận xét và file của bạn. Mid-Year chỉ để định hướng, không tính điểm.'],
}

/** The Mid-Year block of a goal sheet (brief INC-06 screen 4; docx 4.7, 4.8): one line on the stage, 4 number cards,
 *  Lưu nháp / Submit of the side being rated (off with the backend's reason), the KRA with their KPI cards (two sides,
 *  progress, comments) and the comment chung. Everything shown and every check comes from the backend. */
export default function MidYearPanel({ gsId, place }: Props) {
  const q = useMidYear(gsId)
  const qc = useQueryClient()
  const b = q.data
  const wanted = place === 'view' ? null : SIDE[place]
  const editing = wanted && b && (b.allowed_actions.includes(ACT[wanted].save)) ? wanted : null
  const d = useSideDraft(b, editing)
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [confirm, setConfirm] = useState(false)
  const [rubric, setRubric] = useState<MyKpi | null>(null)
  const [busy, setBusy] = useState(false)
  if (q.isLoading) return <Skeleton className="h-96 w-full" />
  if (q.isError || !b) return <p className="text-sm text-destructive">Không mở được Mid-Year của {gsId}: {errorText(q.error)}</p>
  if (b.status === 'Exception') return <EmptyState icon={SearchX} title="Goal sheet chưa có mục tiêu" text={b.banner ?? 'Goal sheet Exception không có Mid-Year.'} />
  const done = (x: MidYear) => { setErrors({}); refresh(qc, x) }
  const write = async (submit: boolean) => {
    if (!editing) return
    setBusy(true)
    const call = submit ? submitSide : saveSide
    const { data, error } = await call(b.goal_sheet_id, editing, b.revision, d.lines())
    setBusy(false)
    setConfirm(false)
    if (error) {
      setErrors((error as ApiError).fields ?? {})
      toast.error(errorText(error))
      return
    }
    done(data!)
    toast.success(submit ? `Đã ${SUBMIT_TEXT[editing][0]}` : 'Đã lưu nháp')
  }
  const sideDone = wanted === 'Employee' ? !!b.self_side.submitted_at : wanted === 'L1' ? !!b.l1_side.submitted_at : false
  const blockedSubmit = wanted && !sideDone ? b.blocked[ACT[wanted].submit] : undefined      // submitted: no buttons at all
  const canFile = { Employee: b.allowed_actions.includes('file_self') && editing === 'Employee', L1: b.allowed_actions.includes('file_l1') && editing === 'L1' }
  const canComment = b.allowed_actions.includes('comment')
  const c = b.counts
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center gap-3">
        {b.banner && <p role="status" className="min-w-0 flex-1 rounded-lg border bg-muted/40 px-4 py-3 text-sm">{b.banner}</p>}
        {b.my_incomplete && <span className="inline-flex h-7 items-center gap-1 rounded-full bg-destructive/10 px-3 text-sm font-medium text-destructive">
          <TriangleAlert aria-hidden className="size-4" />Mid-Year chưa hoàn tất</span>}
        {wanted && (editing || blockedSubmit) && (
          <div className="flex shrink-0 gap-2">
            <Button variant="outline" disabled={!editing || busy} onClick={() => write(false)}><Save className="size-4" />Lưu nháp</Button>
            <Button disabled={!editing || busy} title={editing ? undefined : blockedSubmit} onClick={() => setConfirm(true)}>
              <Send className="size-4" />{SUBMIT_TEXT[wanted][0]}</Button>
          </div>
        )}
      </div>
      {wanted && !editing && blockedSubmit && <p className="text-sm text-muted-foreground">{blockedSubmit}</p>}
      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Tự đánh giá" value={c.self === null ? '—' : `${c.self} / ${c.kpis}`}
          hint={b.self_side.submitted_at ? `Đã Submit ${fmtAt(b.self_side.submitted_at)}` : 'Chưa Submit'} />
        <StatCard label="L1 chấm" value={c.l1 === null ? '—' : `${c.l1} / ${c.kpis}`}
          hint={b.l1_side.submitted_at && b.l1_side.visible ? `Đã Submit ${fmtAt(b.l1_side.submitted_at)}${b.l1_side.submitted_by ? ` · ${b.l1_side.submitted_by}` : ''}`
            : b.rater ? `Người chấm: ${b.rater.full_name}${b.rater.acting_for ? ` (làm thay cho ${b.rater.acting_for.full_name})` : ''}` : 'Chưa có người chấm'} />
        <StatCard label="Comment" value={c.comments} hint={`Mở tới hết ${fmt(b.dates.comments_until)}`} />
        <StatCard label="Hạn" value={fmt(b.dates.close).slice(0, 5)}
          hint={`Tự đánh giá ${fmt(b.dates.self_due).slice(0, 5)} · L1 ${fmt(b.dates.l1_due).slice(0, 5)} (hạn để nhắc) · Đóng ${fmt(b.dates.close)}`} />
      </div>
      {b.kras.map((kra) => (
        <section key={kra.kra_code} className="space-y-3" aria-label={`KRA ${kra.kra_code}`}>
          <h3 className="flex flex-wrap items-center gap-2 text-base font-semibold">
            <span className="font-mono text-sm text-muted-foreground">{kra.kra_code}</span>{kra.kra_name}<WeightPill value={kra.kra_weight} />
          </h3>
          <ul className="space-y-4">
            {kra.kpis.map((k) => (
              <KpiRating key={k.kpi_code} b={b} k={k} editing={editing} edit={editing ? d.draft[k.kpi_code] ?? null : null} errors={errors}
                canFile={canFile} canComment={canComment} onDone={done} onRubric={() => setRubric(k)}
                onAchievement={(v) => d.setAchievement(k.kpi_code, v)} onLevel={(v) => d.setLevel(k.kpi_code, v)} onNote={(v) => d.setNote(k.kpi_code, v)} />
            ))}
          </ul>
        </section>
      ))}
      <Card><CardContent className="space-y-3">
        <h3 className="flex items-center gap-2 text-base font-semibold"><MessageSquare className="size-4" />Comment chung</h3>
        <CommentThread gsId={b.goal_sheet_id} kpi={null} items={b.comments} canWrite={canComment} onDone={done} label="Comment chung" />
      </CardContent></Card>
      {editing && <ConfirmBox open={confirm} onClose={() => setConfirm(false)} onConfirm={() => write(true)} confirm="Submit"
        title={`${SUBMIT_TEXT[editing][0]} ${b.cycle_code}?`} text={SUBMIT_TEXT[editing][1]} />}
      <Dialog open={!!rubric} onOpenChange={(o) => !o && setRubric(null)}>
        <DialogContent className="max-h-[90vh] overflow-y-auto sm:max-w-4xl">
          {rubric && <>
            <DialogHeader>
              <DialogTitle>Rubric của {rubric.kpi_code} · {rubric.kpi_name}</DialogTitle>
              <DialogDescription>Bản chụp lúc giao goal sheet. Mid-Year của KPI cộng dồn so với mốc giữa năm = 50% target (BR-17.5).</DialogDescription>
            </DialogHeader>
            <RubricGrid rubric={rubric.rubric} progressType={rubric.progress_type} unit={rubric.unit} plain />
          </>}
        </DialogContent>
      </Dialog>
    </div>
  )
}
