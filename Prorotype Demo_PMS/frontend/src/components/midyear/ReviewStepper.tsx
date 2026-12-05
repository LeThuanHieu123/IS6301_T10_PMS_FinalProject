import { Check, Minus } from 'lucide-react'
import type { MidYear } from '@/data/midyear'
import { yeOf } from '@/data/yearend'
import { fmt } from '@/lib/format'
import { fmtAt } from '@/lib/stamps'
import { TONE_CLASS } from '@/lib/status'

type State = 'done' | 'current' | 'upcoming' | 'missed'
type Step = { key: string; title: string; done: boolean; note: string }

function steps(b: MidYear): Step[] {
  const day = (iso: string) => fmtAt(iso).slice(0, 10)
  const ye = yeOf(b)
  if (ye) {                                        // Year-End (INC-7a): the due date of the person, the 5B flag, then publish
    const sent = b.self_side.submitted_at
    return [
      { key: 'self', title: 'Tự đánh giá', done: !!sent || ye.self_missing,
        note: sent ? `Đã Submit ${day(sent)}` : ye.self_missing ? 'Thiếu self-rating: tính 5B' : `Hạn ${fmt(ye.self_due).slice(0, 5)}` },
      { key: 'l1', title: 'L1 đánh giá', done: !!b.l1_side.submitted_at || ye.l1_missing,
        note: b.l1_side.submitted_at ? `Đã Submit ${day(b.l1_side.submitted_at)}` : ye.l1_missing ? 'Thiếu L1 rating'
          : `Hạn nhắc ${fmt(ye.l1_due).slice(0, 5)}` },
      { key: 'done', title: 'Công bố', done: b.status === 'Published', note: b.status === 'Published' ? 'Đã công bố' : 'Sau chuẩn hóa' },
    ]
  }
  return [
    { key: 'self', title: 'Tự đánh giá', done: !!b.self_side.submitted_at,
      note: b.self_side.submitted_at ? `Đã Submit ${day(b.self_side.submitted_at)}` : `Hạn nhắc ${fmt(b.dates.self_due).slice(0, 5)}` },
    { key: 'l1', title: 'L1 đánh giá', done: !!b.l1_side.submitted_at,
      note: b.l1_side.submitted_at ? `Đã Submit ${day(b.l1_side.submitted_at)}` : `Hạn nhắc ${fmt(b.dates.l1_due).slice(0, 5)}` },
    { key: 'done', title: 'Hoàn tất', done: b.status === 'MY Completed', note: b.status === 'MY Completed' ? `Đã đóng ${fmt(b.dates.close)}` : `Đóng ${fmt(b.dates.close)}` },
  ]
}

/** Where each step stands, read only from the Submit dates and the status the backend sent: the first step not done waits
 *  now; once Mid-Year is closed nothing waits, and a step closed without its Submit is "missed" (TS-31.1). */
function states(list: Step[], closed: boolean): State[] {
  const current = closed ? -1 : list.findIndex((s) => !s.done)
  return list.map((s, i) => (s.done ? 'done' : i === current ? 'current' : closed ? 'missed' : 'upcoming'))
}

const WORD: Record<State, string> = { done: 'Xong', current: 'Đang chờ', upcoming: 'Chưa tới', missed: 'Chưa Submit' }
// The mark of a step: green ✓ = done (status colour "xong"); Rose with a halo = the step waiting now (Rose = what is selected);
// a hollow number = not reached; a dashed grey "–" = closed without its Submit. Each also has its word (colour never alone).
const NODE: Record<State, string> = {
  done: 'bg-green-600 text-white',
  current: 'bg-primary text-primary-foreground ring-4 ring-primary/15',
  upcoming: 'border-2 border-input bg-card text-muted-foreground',
  missed: 'border-2 border-dashed border-input bg-muted text-muted-foreground',
}
// Only the step waiting now and a missed step carry a chip: the eye goes to where the review stands.
const CHIP: Partial<Record<State, string>> = { current: 'bg-primary/10 text-primary', missed: TONE_CLASS.neutral }

function Node({ state, n }: { state: State; n: number }) {
  return (
    <span data-testid="step-node" aria-hidden className={`grid size-9 shrink-0 place-items-center rounded-full text-sm font-semibold tabular-nums transition-colors duration-300 motion-reduce:transition-none ${NODE[state]}`}>
      {state === 'done' ? <Check className="size-5" strokeWidth={3} /> : state === 'missed' ? <Minus className="size-4" strokeWidth={3} /> : n}
    </span>
  )
}

/** The line to the next step: filled green once this step is done. The fill grows with `transform` when a Submit lands
 *  (an answer to the user's action, CR-028 mục 6: no layout work per frame); no movement under "giảm chuyển động". */
function Line({ filled }: { filled: boolean }) {
  return (
    <span data-testid="step-line" data-filled={filled} aria-hidden className="relative mx-3 h-1 min-w-6 flex-1 overflow-hidden rounded-full bg-border">
      <span className="absolute inset-0 origin-left rounded-full bg-green-600 transition-transform duration-500 ease-out motion-reduce:transition-none"
        style={{ transform: `scaleX(${filled ? 1 : 0})` }} />
    </span>
  )
}

/** The steps of Mid-Year, "Tự đánh giá → L1 đánh giá → Hoàn tất" (decision 0027 B2; decision 0031 E6): the first frame of the
 *  Mid-Year block, full width, so it is seen first and says at a glance where the review stands. Each step: a 36 px mark,
 *  then its name, a chip on the step waiting now ("Đang chờ") or a step closed without Submit, and its date (Submit day,
 *  reminder day or closing day). The lines between the marks fill as the steps are done. */
export default function ReviewStepper({ b }: { b: MidYear }) {
  const list = steps(b)
  const round = yeOf(b) ? 'Year-End' : 'Mid-Year'
  const state = states(list, round === 'Mid-Year' && b.status === 'MY Completed')   // Year-End: no "missed" step (PR #3)
  return (
    <section aria-label={`Tiến trình ${round}`} className="rounded-xl border bg-card px-6 py-5">
      <ol aria-label={`Các bước ${round}`} className="grid grid-cols-[1fr_1fr_auto]">
        {list.map((s, i) => {
          const st = state[i]
          const last = i === list.length - 1
          return (
            <li key={s.key} data-state={st} aria-current={st === 'current' ? 'step' : undefined} className="min-w-0">
              <div className="flex items-center">
                <Node state={st} n={i + 1} />
                {!last && <Line filled={st === 'done'} />}
              </div>
              <div className={`mt-3 space-y-1 ${last ? '' : 'pr-4'}`}>
                <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                  <span className={`text-value font-semibold ${st === 'upcoming' || st === 'missed' ? 'text-muted-foreground' : 'text-foreground'}`}>{s.title}</span>
                  {CHIP[st]
                    ? <span className={`inline-flex h-6 items-center rounded-full px-2.5 text-xs font-semibold whitespace-nowrap ${CHIP[st]}`}>{WORD[st]}</span>
                    : <span className="sr-only">: {WORD[st]}</span>}
                </div>
                <p className={`text-sm tabular-nums ${st === 'current' ? 'font-medium text-foreground' : 'text-muted-foreground'}`}>{s.note}</p>
              </div>
            </li>
          )
        })}
      </ol>
    </section>
  )
}
