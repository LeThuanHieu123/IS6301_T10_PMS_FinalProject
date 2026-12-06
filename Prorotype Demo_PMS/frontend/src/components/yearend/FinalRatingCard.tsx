import { useId, useState } from 'react'
import { ChevronDown } from 'lucide-react'
import type { MidYear } from '@/data/midyear'
import { finalOf, type FinalResult } from '@/data/yearend'
import { fmt } from '@/lib/format'
import { pctText } from '@/lib/norm'
import { AFTER_PUBLISH } from '@/lib/review'
import LevelResultCard from '@/components/rating/LevelResultCard'
import NoticeBanner from '@/components/NoticeBanner'
import { Button } from '@/components/ui/button'

/** "−5%" of a level (menu 4). */
const pct = (v: number) => pctText(String(v)) ?? ''

/** "Xem chi tiết chuẩn hóa" (CR-031, decision 0034 B4.3, C5; only the L1 and HR get these numbers, PM-35): the level of the
 *  pool, the level of his own with its reason when menu 4 gave one, then the computation of the score after normalization.
 *  Every number comes from the backend (normalization/final_view.py); this only puts them in words. */
function Details({ f }: { f: FinalResult }) {
  const [open, setOpen] = useState(false)
  const id = useId()
  const applied = f.pct ?? 0
  return (
    <div className="space-y-2">
      <Button type="button" variant="outline" size="sm" aria-expanded={open} aria-controls={id} onClick={() => setOpen(!open)}>
        Xem chi tiết chuẩn hóa<ChevronDown aria-hidden className={`transition-transform motion-reduce:transition-none ${open ? 'rotate-180' : ''}`} />
      </Button>
      <div id={id} hidden={!open} className="mx-auto max-w-xl space-y-1 rounded-lg border bg-card px-4 py-3 text-left text-sm text-foreground">
        {f.pool_pct != null && <p>Mức chuẩn hóa của campus: <b className="font-semibold tabular-nums">{pct(f.pool_pct)}</b></p>}
        {f.own_pct != null && <p>Chỉnh riêng: <b className="font-semibold tabular-nums">{pct(f.own_pct)}</b>{f.own_reason && <> · Lý do: {f.own_reason}</>}</p>}
        {f.pre_score != null && f.score != null && (
          <p className="tabular-nums">Điểm sau chuẩn hóa: {f.pre_score.toFixed(4)} × (1 {applied < 0 ? '−' : '+'} {pctText(String(Math.abs(applied)), false)})
            {' = '}<b className="font-semibold">{f.score.toFixed(4)}</b> → <b className="font-semibold">{f.level}</b></p>
        )}
      </div>
    </div>
  )
}

/** The card of a final rating not there yet: a dashed frame. */
function Pending({ text }: { text: string }) {
  return (
    <section aria-label="Final rating" className="space-y-1 rounded-xl border-2 border-dashed border-input bg-card px-5 py-6 text-center">
      <h4 className="text-base font-bold">Final rating</h4>
      <p className="text-sm text-muted-foreground">{text}</p>
    </section>
  )
}

/** The final rating at the end of "Kết quả Year-End" (CR-031, decision 0034 B4.3; PM-35, BR-36.5, BR-36.8, BR-44.6). After
 *  publish: the level after normalization (the Indigo block of CR-029), "Sau chuẩn hóa, công bố …", and for the L1 and HR the
 *  button "Xem chi tiết chuẩn hóa"; the employee reads only "Đã điều chỉnh khi chuẩn hóa" when it applies, never the
 *  percent (Q-04). Before publish: a dashed card; a goal sheet that never reaches normalization (no L1 rating) says so. */
export default function FinalRatingCard({ b }: { b: MidYear }) {
  const f = finalOf(b)
  if (f?.missing) return <NoticeBanner tone="warning" title={f.message ?? 'Chưa có kết quả'} />
  if (!f) {
    const out = b.steps.find((s) => s.key === 'publish')
    if (out?.state === 'skipped') return <Pending text={out.note} />
    return <Pending text={b.viewer === 'EMP' ? AFTER_PUBLISH : 'Có sau khi chuẩn hóa và công bố'} />
  }
  const note = `Sau chuẩn hóa${f.published_date ? `, công bố ${fmt(f.published_date)}` : ''}`
  return (
    <LevelResultCard r={b.result} title="Final rating" note={note} sides={false}>
      {f.pct != null ? <Details f={f} /> : f.note && <p className="text-sm font-medium text-tertiary">{f.note}</p>}
    </LevelResultCard>
  )
}
