import { CircleAlert, CircleCheck } from 'lucide-react'
import type { Draft } from '@/data/useSideDraft'
import type { MyKpi, Side } from '@/data/midyear'
import { progressView } from '@/lib/progress'
import { TONE_CLASS } from '@/lib/status'
import Labeled from '@/components/ds/Labeled'
import ReviewProgress from '@/components/midyear/ReviewProgress'

type Props = { k: MyKpi; editing: Side | null; edit: Draft | null }

/** The progress of the KPI (decision 0031 B8, CR-028 mục 8), one shape for every kind of KPI: the title ("Tiến độ" or
 *  "Tiến độ giữa năm") with the figure on the right in Indigo, the bar, then a grid with the label above each value, the same
 *  columns as Target / Achievement above it: "Tính theo", "So với target", and for a cumulative KPI "Mốc giữa năm" with
 *  "Đạt / Chưa đạt mốc giữa năm" (BR-17.6, green / amber like the status colours, always with an icon and words).
 *  It follows the L1 box when the reader may see it, else the employee's (BR-17.4); while a side is typed the numbers are
 *  the live ones the backend answered (`edit.hint`). Nothing is computed here. */
export default function KpiProgress({ k, editing, edit }: Props) {
  const mine = editing === 'Employee' ? 'self' : editing === 'L1' ? 'l1' : null
  const live = mine && edit && (!k.bar || k.bar.source === mine) ? edit.hint : null
  const source = live ? mine : k.bar?.source
  const shown = live ?? k.bar
  const ach = live && edit ? (edit.achievement.trim() === '' ? null : Number(edit.achievement)) : source === 'l1' ? k.l1?.achievement : k.self?.achievement
  const v = progressView(k, shown, ach, source)
  const reached = v.milestone?.reached
  return (
    <section aria-label={v.title} className="space-y-3">
      <div className="flex items-baseline justify-between gap-4">
        <h4 className="text-base font-semibold">{v.title}</h4>
        <span className="text-2xl leading-none font-semibold text-tertiary tabular-nums">{v.figure}</span>
      </div>
      <ReviewProgress bare fill={shown?.fill} progress={shown?.progress} label={`${v.title} của ${k.kpi_code}`} valueText={v.figure} />
      {v.rows.length === 0
        ? <p className="text-sm text-muted-foreground">Nhập achievement để thấy tiến độ</p>
        : (
          <div className="grid gap-5 pt-1 sm:grid-cols-3">
            {v.rows.map((r) => <Labeled key={r.label} label={r.label}><span className="tabular-nums">{r.value}</span></Labeled>)}
            {v.milestone && (
              <Labeled label="Mốc giữa năm (50% target)">
                <span className="tabular-nums">{v.milestone.base}</span>
                <span className={`mt-2 flex w-fit items-center gap-1.5 rounded-full px-2.5 py-0.5 text-sm font-medium ${reached ? TONE_CLASS.success : TONE_CLASS.warning}`}>
                  {reached ? <CircleCheck aria-hidden className="size-4" /> : <CircleAlert aria-hidden className="size-4" />}
                  {reached ? 'Đạt mốc giữa năm' : 'Chưa đạt mốc giữa năm'}
                </span>
              </Labeled>
            )}
          </div>
        )}
    </section>
  )
}
