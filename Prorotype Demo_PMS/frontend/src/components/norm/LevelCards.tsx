import { TriangleAlert } from 'lucide-react'
import type { LevelRow } from '@/data/normalization'
import { FOCUS_RING } from '@/lib/focus'
import { LINE, devText, shareText } from '@/lib/norm'
import { OFF_GUIDELINE } from '@/lib/status'

type Props = { rows: LevelRow[]; value: string; onChange: (level: string) => void }

/** One line of a card: the name above, then "2 nhân viên · 12%" (the number in bold with the word "nhân viên", the % light). */
function Line({ name, people, share }: { name: string; people: number; share: string | null }) {
  return (
    <div>
      <dt className="text-muted-foreground">{name}</dt>
      <dd className="tabular-nums"><b className="text-sm font-semibold text-foreground">{people}</b> nhân viên<span className="text-muted-foreground"> · {share}</span></dd>
    </div>
  )
}

/** 10 level cards 5B … 1A (docx Bảng 41 "Thẻ từng mức"; BR-27.1; CR-033, decision 0035 B4, B9; CR-034, decision 0036 B1,
 *  B3): three lines with one pattern "people · %" under the names of the bell curve: Ideal (Standard) = people by the
 *  guideline as a whole number (backend), Actual (Pre Norm), Final (Post Norm). The name sits above its value so a narrow
 *  card never breaks a line. Corner: "Lệch +35,4%" = Final − standard. Off the guideline on Final while the campus is not
 *  published (backend `alert`): the same card, stronger (thick amber frame, light amber ground, bold "Lệch" with an icon);
 *  a published campus keeps every card plain, its deviation still written. The columns follow the width of the board itself (container query), so no card ever breaks a line:
 *  a card needs ~155 px, so 5 a row from 832 px (1280 - 1535 px laptops: 2 rows × 5), 10 a row only from 1664 px (very
 *  wide screens), 2 a row below 832 px. Pressing a card filters the people table under it; pressing it again shows
 *  everybody. */
export default function LevelCards({ rows, value, onChange }: Props) {
  return (
    <div className="@container">
      <div role="group" aria-label="Lọc nhân viên theo mức" className="grid grid-cols-2 gap-3 @min-[52rem]:grid-cols-5 @min-[104rem]:grid-cols-10">
        {[...rows].reverse().map((r) => {
          const off = r.alert
          const on = value === r.level_code
          return (
            <button key={r.level_code} type="button" aria-pressed={on} onClick={() => onChange(on ? '' : r.level_code)}
              title={`Chuẩn ${shareText(r.standard_share)} ± ${shareText(r.tolerance)} (${r.expected_people} nhân viên)`}
              className={`min-w-0 rounded-xl border p-3.5 text-left text-xs shadow-xs transition-colors ${FOCUS_RING} ${
                on ? 'border-primary bg-primary/5 ring-1 ring-primary/30' : off ? OFF_GUIDELINE.card : 'bg-card hover:border-primary/40'}`}>
              <div className="mb-2.5 flex items-center justify-between gap-1">
                <span className="text-base font-bold">{r.level_code}</span>
                <span className={`inline-flex items-center gap-1 whitespace-nowrap tabular-nums ${off ? OFF_GUIDELINE.text : 'text-muted-foreground'}`}>
                  {off && <TriangleAlert aria-hidden className="size-3.5 shrink-0" />}Lệch {devText(r.post_deviation)}
                </span>
              </div>
              <dl className="space-y-1.5">
                <Line name={LINE.ideal} people={r.expected_people} share={shareText(r.standard_share)} />
                <Line name={LINE.actual} people={r.count} share={shareText(r.share)} />
                <Line name={LINE.final} people={r.post_count} share={shareText(r.post_share)} />
              </dl>
            </button>
          )
        })}
      </div>
    </div>
  )
}
