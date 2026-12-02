import { TriangleAlert } from 'lucide-react'
import type { LevelRow } from '@/data/normalization'
import { FOCUS_RING } from '@/lib/focus'
import { pctText, shareText } from '@/lib/norm'
import { OFF_GUIDELINE } from '@/lib/status'

type Props = { rows: LevelRow[]; value: string; onChange: (level: string) => void }

/** 10 level cards 5B … 1A (docx Bảng 41 "Thẻ từng mức: Standard, Actual, Post Norm, % lệch"; BR-27.1): standard share,
 *  people before and after with their share, the deviation (actual − standard, percentage points). A level off the
 *  guideline has an amber frame, an icon and the word "Lệch" (colour is never the only sign). Pressing a card filters the
 *  people table under it; pressing it again shows everybody. */
export default function LevelCards({ rows, value, onChange }: Props) {
  return (
    <div role="group" aria-label="Lọc người theo mức" className="grid grid-cols-2 gap-2.5 sm:grid-cols-5 xl:grid-cols-10">
      {[...rows].reverse().map((r) => {
        const off = r.warn || r.post_warn
        const on = value === r.level_code
        return (
          <button key={r.level_code} type="button" aria-pressed={on} onClick={() => onChange(on ? '' : r.level_code)}
            title={`Chuẩn ${shareText(r.standard_share)} ± ${shareText(r.tolerance)} (${Number(r.expected).toFixed(1)} người)`}
            className={`rounded-xl border p-3 text-left text-xs shadow-xs transition-colors ${FOCUS_RING} ${
              on ? 'border-primary bg-primary/5 ring-1 ring-primary/30' : off ? `${OFF_GUIDELINE.card} bg-card` : 'bg-card hover:border-primary/40'}`}>
            <div className="mb-2 flex items-center justify-between gap-1">
              <span className="text-base font-bold">{r.level_code}</span>
              <span className={`tabular-nums ${Number(r.deviation) > 0 ? 'text-tertiary' : 'text-muted-foreground'}`}>{pctText(r.deviation)}</span>
            </div>
            <dl className="space-y-1 text-muted-foreground">
              <div className="flex justify-between"><dt>Standard</dt><dd className="tabular-nums text-foreground">{shareText(r.standard_share)}</dd></div>
              <div className="flex justify-between"><dt>Actual</dt><dd className="tabular-nums text-foreground">{r.count} · {shareText(r.share)}</dd></div>
              <div className="flex justify-between"><dt>Post Norm</dt><dd className="tabular-nums text-foreground">{r.post_count} · {shareText(r.post_share)}</dd></div>
            </dl>
            {off && <div className={`mt-2 flex items-center gap-1 font-medium ${OFF_GUIDELINE.text}`}><TriangleAlert aria-hidden className="size-3.5" />Lệch</div>}
          </button>
        )
      })}
    </div>
  )
}
