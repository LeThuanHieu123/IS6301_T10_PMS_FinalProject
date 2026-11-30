import type { Draft } from '@/data/useSideDraft'
import type { MyKpi, Side } from '@/data/midyear'
import { progressLines } from '@/lib/progress'
import ReviewProgress from '@/components/midyear/ReviewProgress'

type Props = { k: MyKpi; editing: Side | null; edit: Draft | null }

/** The block "Progress" of the KPI drawer (CR-026 mục F.6, BR-17.4): the label with, on the right, the box it follows; the big
 *  bar with its number; under it one idea per line. It follows the L1 box when the reader may see it, else the employee's;
 *  while a side is being typed the numbers are the live ones the backend answered (`edit.hint`). Nothing is computed here. */
export default function KpiProgress({ k, editing, edit }: Props) {
  const mine = editing === 'Employee' ? 'self' : editing === 'L1' ? 'l1' : null
  const live = mine && edit && (!k.bar || k.bar.source === mine) ? edit.hint : null
  const source = live ? mine : k.bar?.source
  const shown = live ?? k.bar
  const ach = live && edit ? (edit.achievement.trim() === '' ? null : Number(edit.achievement)) : source === 'l1' ? k.l1?.achievement : k.self?.achievement
  return (
    <section aria-label="Progress" className="space-y-2">
      <div className="flex items-baseline justify-between gap-3">
        <span className="text-sm text-muted-foreground">Progress</span>
        {source && <span className="text-xs text-muted-foreground">{source === 'l1' ? 'Theo ô Achievement (Manager)' : 'Theo ô Achievement (Emp.)'}</span>}
      </div>
      <ReviewProgress fill={shown?.fill} progress={shown?.progress} label={`Progress của ${k.kpi_code}`} />
      {shown && <ul className="space-y-1 text-sm">{progressLines(k, shown, ach).map((line) => <li key={line}>{line}</li>)}</ul>}
    </section>
  )
}
