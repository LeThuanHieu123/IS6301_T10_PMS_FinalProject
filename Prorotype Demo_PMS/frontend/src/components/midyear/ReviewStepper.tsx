import { Check, Minus, TriangleAlert } from 'lucide-react'
import type { MidYear } from '@/data/midyear'
import { phaseOf } from '@/data/yearend'
import { TONE_CLASS } from '@/lib/status'
import { Button } from '@/components/ui/button'

type Step = MidYear['steps'][number]
type State = Step['state']

/** What a screen reader hears for a step without a chip (the chip, when there, says it). */
const WORD: Record<State, string> = { done: 'Xong', current: 'Đang chờ', upcoming: 'Chưa tới', missed: 'Chưa Submit', skipped: 'Không áp dụng' }
// The mark of a step: green ✓ = done (status colour "xong"); Rose with a halo = the step waiting now (Rose = what is selected);
// a hollow number = not reached; a dashed grey "–" = closed without its Submit; amber "!" = a missing side (5B, no L1
// rating; the warning colour of the status palette); a faint dashed ring = a step this goal sheet never reaches.
const NODE: Record<State, string> = {
  done: 'bg-green-600 text-white',
  current: 'bg-primary text-primary-foreground ring-4 ring-primary/15',
  upcoming: 'border-2 border-input bg-card text-muted-foreground',
  missed: 'border-2 border-dashed border-input bg-muted text-muted-foreground',
  skipped: 'border-2 border-dashed border-border bg-card',
}
const WARN_NODE = `border-2 border-amber-500 ${TONE_CLASS.warning}`
const CHIP: Partial<Record<State, string>> = { current: 'bg-primary/10 text-primary', missed: TONE_CLASS.neutral }
const COLS: Record<number, string> = { 3: 'grid-cols-[1fr_1fr_auto]', 4: 'grid-cols-[1fr_1fr_1fr_auto]' }

function Node({ s, n }: { s: Step; n: number }) {
  const mark = s.state === 'done' ? <Check className="size-5" strokeWidth={3} />
    : s.state === 'missed' ? (s.warn ? <span className="text-base font-bold">!</span> : <Minus className="size-4" strokeWidth={3} />)
      : s.state === 'skipped' ? null : n
  return (
    <span data-testid="step-node" aria-hidden className={`grid size-9 shrink-0 place-items-center rounded-full text-sm font-semibold tabular-nums transition-colors duration-300 motion-reduce:transition-none ${s.state === 'missed' && s.warn ? WARN_NODE : NODE[s.state]}`}>
      {mark}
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

/** The steps of the review (decision 0027 B2, decision 0031 E6, CR-031 / decision 0034 B1, B2): Mid-Year "Tự đánh giá → L1
 *  đánh giá → Hoàn tất", Year-End "Tự đánh giá → L1 đánh giá → Chuẩn hóa → Công bố". The first frame of the block, full
 *  width: where the review stands, the missing sides and the flag "chưa hoàn tất" included (no other status line). Every
 *  state, chip and line comes from the backend (`steps`, services/rating/steps.py); this only draws them. The step
 *  "Công bố" of a published goal sheet links to its result (`onResults`: tab Tổng kết, block "Kết quả Year-End"). */
export default function ReviewStepper({ b, onResults }: { b: MidYear; onResults?: () => void }) {
  const round = phaseOf(b) === 'YE' ? 'Year-End' : 'Mid-Year'
  const list = b.steps
  return (
    <section aria-label={`Tiến trình ${round}`} className="rounded-xl border bg-card px-6 py-5">
      <ol aria-label={`Các bước ${round}`} className={`grid ${COLS[list.length] ?? COLS[3]}`}>
        {list.map((s, i) => {
          const st = s.state
          const last = i === list.length - 1
          const chip = s.chip && (st === 'missed' && s.warn ? TONE_CLASS.warning : CHIP[st] ?? TONE_CLASS.neutral)
          return (
            <li key={s.key} data-state={st} data-warn={s.warn} aria-current={st === 'current' ? 'step' : undefined} className="min-w-0">
              <div className="flex items-center">
                <Node s={s} n={i + 1} />
                {!last && <Line filled={st === 'done'} />}
              </div>
              <div className={`mt-3 space-y-1 ${last ? '' : 'pr-4'}`}>
                <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                  <span className={`text-value font-semibold ${st === 'done' || st === 'current' ? 'text-foreground' : 'text-muted-foreground'}`}>{s.title}</span>
                  {s.chip
                    ? <span className={`inline-flex h-6 items-center rounded-full px-2.5 text-xs font-semibold whitespace-nowrap ${chip}`}>{s.chip}</span>
                    : <span className="sr-only">: {WORD[st]}</span>}
                </div>
                <p className={`flex items-start gap-1 text-sm tabular-nums ${s.warn ? 'font-medium text-destructive' : st === 'current' ? 'font-medium text-foreground' : 'text-muted-foreground'}`}>
                  {s.warn && <TriangleAlert aria-hidden className="mt-0.5 size-4 shrink-0" />}{s.note}
                </p>
                {s.link === 'results' && onResults && (
                  <Button type="button" variant="link" size="sm" className="h-8 px-0" onClick={onResults}>Xem kết quả</Button>
                )}
              </div>
            </li>
          )
        })}
      </ol>
    </section>
  )
}
