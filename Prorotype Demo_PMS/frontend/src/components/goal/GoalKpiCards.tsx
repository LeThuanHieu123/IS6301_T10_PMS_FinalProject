import type { ReactNode } from 'react'
import { CircleCheck, CircleDashed } from 'lucide-react'
import type { GoalKpi } from '@/data/goals'
import { FOCUS_RING } from '@/lib/focus'
import { openOnDouble } from '@/lib/openRow'
import { TONE_CLASS } from '@/lib/status'
import { pct } from '@/lib/weights'
import { CHANGED_FRAME, ChangeChip } from '@/components/campus/ChangeNote'
import { WeightPill } from '@/components/template/TemplateKpiCards'

type Props = { kpis: GoalKpi[]; owner: boolean; onRubric: (k: GoalKpi) => void }

function Fact({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="min-w-0">
      <dt className="text-sm text-muted-foreground">{label}</dt>
      <dd className="mt-1 truncate text-value text-foreground">{children}</dd>
    </div>
  )
}

const amount = (v: number, unit?: string | null) => `${v}${unit ? ` ${unit}` : ''}`

/** What changed in a KPI at the last re-apply (BR-39.4), New first then Old; the rubric itself is compared in its popup. */
function OldValues({ k }: { k: GoalKpi }) {
  const o = k.change?.old
  if (!o) return <p className="text-sm text-muted-foreground">KPI mới được thêm khi áp lại.</p>
  const rows: [string, string, string][] = []
  if (o.weight_in_kra !== k.weight_in_kra) rows.push(['Trọng số trong KRA', `${pct(k.weight_in_kra)}`, `${pct(o.weight_in_kra)}`])
  if (o.target !== k.target || o.unit !== k.unit) rows.push(['Target', amount(k.target, k.unit), amount(o.target, o.unit)])
  if (o.progress_type !== k.progress_type) rows.push(['Cách đo', k.progress_type, o.progress_type])
  if (o.direction !== k.direction) rows.push(['Chiều tốt', k.direction, o.direction])
  if (o.auto_rating !== k.auto_rating) rows.push(['Auto Rating', k.auto_rating === 'Y' ? 'Automation' : 'Manual', o.auto_rating === 'Y' ? 'Automation' : 'Manual'])
  return (
    <div className="space-y-1.5 rounded-lg bg-tertiary/5 p-3 text-sm">
      <div className="font-medium">Thay đổi: {k.change?.kinds.join(', ')}</div>
      {rows.map(([label, now, before]) => (
        <div key={label} className="grid grid-cols-[9rem_1fr] gap-2">
          <span className="text-muted-foreground">{label}</span>
          <span><span className="font-semibold text-tertiary">New</span> {now} · <span className="text-muted-foreground">Old {before}</span></span>
        </div>
      ))}
      {k.change?.kinds.includes('Rubric') && <p className="text-muted-foreground">Rubric: bấm "Xem rubric" để so New / Old.</p>}
    </div>
  )
}

/** The KPI of one KRA of a goal sheet as cards, 2 per row (same card as 2.2): name, the "đã xem rubric" mark for the
 *  employee himself (BR-15.1), Mã KPI, Trọng số trong KRA, Target, Trọng số hiệu lực (BR-03.2), Cách đo, Chiều tốt,
 *  Auto Rating, and "Xem rubric". A KPI changed by the last re-apply is framed in indigo with its Old values. The card has
 *  no page of its own: double-click opens its rubric like "Xem rubric" (decision 0027 B4). */
export default function GoalKpiCards({ kpis, owner, onRubric }: Props) {
  return (
    <ul className="grid gap-4 lg:grid-cols-2" aria-label="KPI của KRA trong goal sheet">
      {kpis.map((k) => (
        <li key={k.kpi_code} className={`flex flex-col gap-3 rounded-xl border bg-card p-5 shadow-xs ${k.change ? CHANGED_FRAME : ''}`}
          onDoubleClick={openOnDouble(() => onRubric(k))}>
          <div className="flex items-start gap-3">
            <span className="min-w-0 flex-1 text-base font-semibold">{k.kpi_name}</span>
            {k.change && <ChangeChip />}
            {owner && (k.viewed
              ? <span className={`inline-flex h-6 items-center gap-1 rounded-full px-2 text-xs font-medium whitespace-nowrap ${TONE_CLASS.success}`}><CircleCheck className="size-3.5" aria-hidden />Đã xem rubric</span>
              : <span className={`inline-flex h-6 items-center gap-1 rounded-full px-2 text-xs font-medium whitespace-nowrap ${TONE_CLASS.warning}`}><CircleDashed className="size-3.5" aria-hidden />Chưa xem rubric</span>)}
          </div>
          <dl className="grid grid-cols-3 gap-x-4 gap-y-3 border-t pt-3">
            <Fact label="Mã KPI"><span className="font-mono">{k.kpi_code}</span></Fact>
            <Fact label="Trọng số trong KRA"><WeightPill value={k.weight_in_kra} /></Fact>
            <Fact label="Target"><span className="tabular-nums">{k.target}</span>{k.unit && <span className="text-muted-foreground"> {k.unit}</span>}</Fact>
            <Fact label="Trọng số hiệu lực"><span className="tabular-nums">{pct(k.effective_weight)}</span></Fact>
            <Fact label="Cách đo">{k.progress_type} · {k.direction}</Fact>
            <Fact label="Auto Rating">{k.auto_rating === 'Y' ? 'Automation' : 'Manual'}</Fact>
          </dl>
          <div className="flex items-center gap-3 border-t pt-3">
            <span className="text-sm text-muted-foreground">Rubric 10 mức{k.cumulative === 'Y' ? ' · KPI cộng dồn trong năm' : ''}</span>
            <button type="button" onClick={() => onRubric(k)} className={`ml-auto rounded-sm text-sm font-medium text-primary underline-offset-4 hover:underline ${FOCUS_RING}`}
              aria-label={`Xem rubric của ${k.kpi_code}`}>Xem rubric</button>
          </div>
          {k.change && <OldValues k={k} />}
        </li>
      ))}
    </ul>
  )
}
