import { Check } from 'lucide-react'
import type { MidYear } from '@/data/midyear'
import { yeOf } from '@/data/yearend'
import { fmt } from '@/lib/format'
import { fmtAt } from '@/lib/stamps'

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

/** The steps of Mid-Year as a bar: "Tự đánh giá → L1 đánh giá → Hoàn tất" (decision 0027 B2, C4). A finished step has a ✓ and
 *  its date; the step waiting now is ringed and shows its reminder date (hạn để nhắc, not a lock); the last shows the closing
 *  day. Colour is never the only sign: every step has its word and its mark. */
export default function ReviewStepper({ b }: { b: MidYear }) {
  const list = steps(b)
  const current = list.findIndex((s) => !s.done)
  return (
    <ol aria-label={yeOf(b) ? 'Các bước Year-End' : 'Các bước Mid-Year'} className="flex flex-wrap items-start gap-x-2 gap-y-3">
      {list.map((s, i) => {
        const now = i === current
        return (
          <li key={s.key} aria-current={now ? 'step' : undefined} className="flex items-start gap-2">
            <span aria-hidden className={`mt-0.5 grid size-6 shrink-0 place-items-center rounded-full text-xs font-semibold ${
              s.done ? 'bg-green-600 text-white' : now ? 'border-2 border-primary text-primary' : 'border-2 border-border text-muted-foreground'}`}>
              {s.done ? <Check className="size-3.5" strokeWidth={3} /> : i + 1}
            </span>
            <div className="leading-tight">
              <div className={`text-sm font-semibold ${s.done || now ? 'text-foreground' : 'text-muted-foreground'}`}>{s.title}<span className="sr-only">{s.done ? ' (xong)' : now ? ' (đang chờ)' : ''}</span></div>
              <div className="mt-0.5 text-xs text-muted-foreground tabular-nums">{s.note}</div>
            </div>
            {i < list.length - 1 && <span aria-hidden className={`mt-3 hidden h-0.5 w-10 sm:block ${s.done ? 'bg-green-600' : 'bg-border'}`} />}
          </li>
        )
      })}
    </ol>
  )
}
