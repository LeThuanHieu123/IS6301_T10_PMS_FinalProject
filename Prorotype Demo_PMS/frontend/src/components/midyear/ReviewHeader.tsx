import { Info, MessageSquare, MessagesSquare, Send, TriangleAlert } from 'lucide-react'
import type { MidYear, Side } from '@/data/midyear'
import { phaseOf, talkOf, yeOf } from '@/data/yearend'
import { useDeadlineNotice } from '@/data/useDeadlineNotice'
import { deadlineLines, isDeadlineBanner } from '@/lib/review'
import CountBadge from '@/components/ds/CountBadge'
import NoticeBanner from '@/components/NoticeBanner'
import ReviewProgress from '@/components/midyear/ReviewProgress'
import ReviewStepper from '@/components/midyear/ReviewStepper'
import { Button } from '@/components/ui/button'

type Props = {
  b: MidYear
  wanted: Side | null                      // the side this screen is for (menu 6: Employee, menu 5: L1, menu 3: none)
  editing: Side | null                     // the side the reader may change now (backend: save_self / save_l1)
  submitText: string
  busy: boolean
  onComment: () => void
  onTalk?: () => void                      // Year-End: the talk L1 ↔ HR (shown only to who may see it, INC-7b)
  onSubmit: () => void
}

/** Top of the Mid-Year block (decision 0027 B2, B6, CR-025 mục F.1, CR-026 mục G): the notice bar of the three deadlines (X closes it, "Xem hạn" opens it
 *  again; a line of another kind stays a plain line), the flag "Mid-Year chưa hoàn tất",
 *  the steps, then one row: the bar "Đã đánh giá x / y KPI" of the side being rated (a reader who only looks has none), the
 *  button Comment with the number of comments and the Submit of that side (off, with the backend's reason, when it may not
 *  be pressed yet; none once the side was submitted). */
export default function ReviewHeader({ b, wanted, editing, submitText, busy, onComment, onTalk, onSubmit }: Props) {
  const done = editing === 'Employee' ? b.counts.self : editing === 'L1' ? b.counts.l1 : null
  const sideDone = wanted === 'Employee' ? !!b.self_side.submitted_at : wanted === 'L1' ? !!b.l1_side.submitted_at : false
  const reason = wanted && !sideDone ? b.blocked[wanted === 'Employee' ? 'submit_self' : 'submit_l1'] : undefined
  const total = b.counts.kpis
  const note = useDeadlineNotice(b)
  const deadline = isDeadlineBanner(b)                       // the line of the deadlines: the notice bar takes its place
  const ye = yeOf(b)                                         // Year-End (INC-7a): no comments (BR-37.1), the 5B flag, the weights
  const talk = talkOf(b)                                     // Year-End (INC-7b): the talk L1 ↔ HR, null for the employee
  return (
    <div className="space-y-4">
      {deadline && !note.closed && (
        <NoticeBanner tone="info" title={ye ? (b.viewer === 'L1' ? 'Hạn đánh giá Year-End' : 'Hạn tự đánh giá Year-End') : 'Hạn đánh giá Mid-Year'} onClose={note.close}>
          {deadlineLines(b).map((line) => <p key={line}>{line}</p>)}
        </NoticeBanner>
      )}
      {((b.banner && !deadline) || (deadline && note.closed) || b.my_incomplete || ye?.self_missing || ye?.l1_missing) && <div className="flex flex-wrap items-center gap-3">
        {b.banner && !deadline && <p role="status" className="min-w-0 flex-1 rounded-lg border bg-muted/40 px-4 py-3 text-sm">{b.banner}</p>}
        {deadline && note.closed && <Button type="button" size="sm" variant="outline" onClick={note.reopen}><Info className="size-4" />Xem hạn</Button>}
        {b.my_incomplete && <span className="inline-flex h-7 items-center gap-1 rounded-full bg-destructive/10 px-3 text-sm font-medium text-destructive">
          <TriangleAlert aria-hidden className="size-4" />Mid-Year chưa hoàn tất</span>}
        {ye?.self_missing && <span className="inline-flex h-7 items-center gap-1 rounded-full bg-destructive/10 px-3 text-sm font-medium text-destructive">
          <TriangleAlert aria-hidden className="size-4" />Thiếu self-rating</span>}
        {ye?.l1_missing && <span className="inline-flex h-7 items-center gap-1 rounded-full bg-destructive/10 px-3 text-sm font-medium text-destructive">
          <TriangleAlert aria-hidden className="size-4" />Thiếu L1 rating</span>}
      </div>}
      {ye && ye.self_weight !== null && <p className="text-sm text-muted-foreground">
        Tỷ lệ tính điểm Year-End: Tự đánh giá {ye.self_weight}% · L1 {ye.l1_weight}% (Appraisal Policy của chu kỳ)</p>}
      <ReviewStepper b={b} />
      <div className="flex flex-wrap items-center gap-x-4 gap-y-3">
        {editing && done !== null && total > 0 && (
          <div className="min-w-60 flex-1 space-y-1">
            <div className="text-sm font-medium">Đã đánh giá {done} / {total} KPI</div>
            <ReviewProgress fill={Math.round((done / total) * 100)} progress={Math.round((done / total) * 100)} label="Đã đánh giá" />
          </div>
        )}
        <div className="ml-auto flex flex-wrap items-center gap-2">
          {phaseOf(b) === 'MY' && <Button type="button" variant="outline" onClick={onComment}><MessageSquare className="size-4" />Comment<CountBadge n={b.counts.comments} /></Button>}
          {talk && onTalk && <Button type="button" variant="outline" onClick={onTalk}><MessagesSquare className="size-4" />Trao đổi với HR<CountBadge n={talk.length} /></Button>}
          {wanted && (editing || reason) && (
            <Button type="button" disabled={!editing || busy} title={editing ? undefined : reason} onClick={onSubmit}><Send className="size-4" />{submitText}</Button>
          )}
        </div>
      </div>
      {wanted && !editing && reason && <p className="text-sm text-muted-foreground">{reason}</p>}
    </div>
  )
}
