import { Award, Info } from 'lucide-react'
import { finalOf } from '@/data/yearend'
import { fmt } from '@/lib/format'
import { pctText } from '@/lib/norm'
import Labeled from '@/components/ds/Labeled'
import NoticeBanner from '@/components/NoticeBanner'

/** Result after publish in the tab Year-End of menus 6, 5, 3 (INC-8; PM-35, BR-36.5, BR-36.8, BR-44.6): final rating, self
 *  total, L1 total; for the L1 and HR also the level applied and the score after normalization; the employee reads the note
 *  "Đã điều chỉnh khi chuẩn hóa" when his final rating differs from the level of his totals, never the percent. A goal sheet
 *  without an L1 rating reads "Chưa có kết quả: thiếu L1 rating". Nothing before publish. */
export default function FinalResultCard({ b }: { b: object }) {
  const f = finalOf(b)
  if (!f) return null
  if (f.missing) return <NoticeBanner tone="warning" title={f.message ?? 'Chưa có kết quả'} />
  return (
    <section aria-label="Kết quả cuối cùng" className="rounded-xl border bg-card p-5 shadow-xs">
      <div className="mb-4 flex flex-wrap items-center gap-3">
        <Award aria-hidden className="size-5 text-tertiary" />
        <h2 className="text-base font-semibold">Kết quả cuối cùng</h2>
        <span className="inline-flex h-7 items-center rounded-full bg-tertiary/10 px-3 text-base font-bold text-tertiary">{f.level}</span>
        {f.published_date && <span className="text-sm text-muted-foreground">Công bố {fmt(f.published_date)}</span>}
      </div>
      <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
        <Labeled label="Final rating">{f.level}</Labeled>
        <Labeled label="Điểm tự đánh giá tổng">{f.self_total?.toFixed(4) ?? '—'}</Labeled>
        <Labeled label="Điểm L1 tổng">{f.l1_total?.toFixed(4) ?? '—'}</Labeled>
        {f.pct !== null && f.pct !== undefined && <Labeled label="Mức chuẩn hóa đã áp">{pctText(String(f.pct))}</Labeled>}
        {f.score !== null && f.score !== undefined && <Labeled label="Điểm sau chuẩn hóa">{f.score.toFixed(4)}</Labeled>}
      </div>
      {f.note && <p className="mt-4 flex items-center gap-1.5 text-sm text-muted-foreground"><Info aria-hidden className="size-4" />{f.note}</p>}
    </section>
  )
}
