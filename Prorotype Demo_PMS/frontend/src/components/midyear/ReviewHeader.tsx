import { memo } from 'react'
import { createPortal } from 'react-dom'
import { CalendarClock, Lock, MessageSquare, MessagesSquare, Send } from 'lucide-react'
import { SUMMARY_BOXES, type MidYear, type Side } from '@/data/midyear'
import { phaseOf, talkOf, yeOf } from '@/data/yearend'
import { useDeadlineNotice } from '@/data/useDeadlineNotice'
import { deadlineLines } from '@/lib/review'
import CountBadge from '@/components/ds/CountBadge'
import IconHintButton from '@/components/ds/IconHintButton'
import NoticeBanner from '@/components/NoticeBanner'
import RatingProgressCard from '@/components/midyear/RatingProgressCard'
import ReviewStepper from '@/components/midyear/ReviewStepper'
import { Button } from '@/components/ui/button'

/** Spots outside the block that the page gives (menu 5, 6; decision 0031 F3, F4): `actions` = the right of the page title
 *  row (Comment, Submit), `nextToSwitch` = right after the switch Mid-Year / Year-End (the icon button "Xem hạn").
 *  Without them (tab Mid-Year of menu 3) both stay inside the block. */
export type HeaderSlots = { actions: HTMLElement | null; nextToSwitch: HTMLElement | null }

type Props = {
  b: MidYear
  wanted: Side | null                      // the side this screen is for (menu 6: Employee, menu 5: L1, menu 3: none)
  editing: Side | null                     // the side the reader may change now (backend: save_self / save_l1)
  submitText: string
  busy: boolean
  slots?: HeaderSlots
  onComment: () => void
  onTalk?: () => void                      // Year-End: the talk L1 ↔ HR (shown only to who may see it, INC-7b)
  onSubmit: () => void
  onResults?: () => void                   // Year-End published: the step "Công bố" opens the result (CR-031)
}

/** Top of the Mid-Year or Year-End block (decision 0027 B2, B6, CR-025 mục F.1, CR-026 mục G, decision 0031, decision 0032
 *  E2, decision 0033 B1, B2, decision 0034 B0, B3): first the notice bar of the phase shown, one thing per line: its
 *  deadlines (Year-End also the Self : L1 weights of the cycle's policy), then the lines of the backend (`notice_lines`):
 *  what opens, what is already closed (a lock), what to do first (the bar turns amber, `notice_tone`). In every case:
 *  cycle running or of an earlier year, tab Mid-Year after the cycle moved on (a notice, so it stands above everything; X
 *  closes it, then the icon button "Xem hạn Mid-Year" / "Xem hạn Year-End" next to the phase switch opens it again, F4).
 *  Then the frame of the steps (where the review stands, missing sides and the flag "chưa hoàn tất" included: no other
 *  status line or chip, 0034 B0), then the card "Tiến độ đánh giá" of the side being rated
 *  (B1, F3; a reader who only looks has none). Same order on menu 6, menu 5 and the tabs of menu 3 (all go through
 *  MidYearPanel). Comment (Mid-Year) or "Trao đổi với HR" (Year-End) and the Submit of that side go to the page title row
 *  (F3): Submit is off, with the backend's reason, when it may not be pressed yet, and gone once submitted. */
function ReviewHeader({ b, wanted, editing, submitText, busy, slots, onComment, onTalk, onSubmit, onResults }: Props) {
  const done = editing === 'Employee' ? b.counts.self : editing === 'L1' ? b.counts.l1 : null
  const mine = editing ? b.summary[editing === 'Employee' ? 'self' : 'l1'] : null
  const boxes = mine ? SUMMARY_BOXES.filter((k) => mine[k].trim() !== '').length : 0
  const sideDone = wanted === 'Employee' ? !!b.self_side.submitted_at : wanted === 'L1' ? !!b.l1_side.submitted_at : false
  const reason = wanted && !sideDone ? b.blocked[wanted === 'Employee' ? 'submit_self' : 'submit_l1'] : undefined
  const total = b.counts.kpis
  const note = useDeadlineNotice(b)
  const ye = yeOf(b)                                         // Year-End (INC-7a): no comments (BR-37.1), the 5B flag
  const talk = talkOf(b)                                     // Year-End (INC-7b): the talk L1 ↔ HR, null for the employee
  const reopen = note.closed && (
    <IconHintButton label={ye ? 'Xem hạn Year-End' : 'Xem hạn Mid-Year'} onClick={note.reopen}><CalendarClock aria-hidden /></IconHintButton>
  )
  const actions = (
    <>
      {phaseOf(b) === 'MY' && <Button type="button" variant="outline" onClick={onComment}><MessageSquare className="size-4" />Comment<CountBadge n={b.counts.comments} /></Button>}
      {talk && onTalk && <Button type="button" variant="outline" onClick={onTalk}><MessagesSquare className="size-4" />Trao đổi với HR<CountBadge n={talk.length} /></Button>}
      {wanted && (editing || reason) && (
        <Button type="button" disabled={!editing || busy} title={editing ? undefined : reason} onClick={onSubmit}><Send className="size-4" />{submitText}</Button>
      )}
    </>
  )
  const reopenHere = reopen && !slots?.nextToSwitch
  return (
    <div className="space-y-4">
      {slots?.actions && createPortal(actions, slots.actions)}
      {slots?.nextToSwitch && reopen && createPortal(reopen, slots.nextToSwitch)}
      {!note.closed && (
        <NoticeBanner tone={b.notice_tone} title={ye ? (b.viewer === 'L1' ? 'Hạn đánh giá Year-End' : 'Hạn tự đánh giá Year-End') : 'Hạn đánh giá Mid-Year'} onClose={note.close}>
          {deadlineLines(b).map((line) => <p key={line}>{line}</p>)}
          {b.notice_lines.map((x) => (
            <p key={x.text} data-kind={x.kind} className={x.kind === 'lock' ? 'flex items-start gap-1.5' : x.kind === 'action' ? 'font-medium' : undefined}>
              {x.kind === 'lock' && <Lock aria-hidden className="mt-0.5 size-3.5 shrink-0" />}{x.text}
            </p>
          ))}
        </NoticeBanner>
      )}
      <ReviewStepper b={b} onResults={onResults} />
      {reopenHere && <div className="flex">{reopen}</div>}
      {editing && done !== null && total > 0 && (
        <RatingProgressCard done={done} total={total} boxes={boxes} boxTotal={SUMMARY_BOXES.length} />
      )}
      {!slots?.actions && <div className="flex flex-wrap items-center justify-end gap-2">{actions}</div>}
      {wanted && !editing && reason && <p className="text-sm text-muted-foreground">{reason}</p>}
    </div>
  )
}

// memo: typing in a KPI drawer re-renders the page, not this part (CR-028 mục 6)
export default memo(ReviewHeader)
