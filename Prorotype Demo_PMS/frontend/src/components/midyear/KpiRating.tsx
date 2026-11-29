import { useState } from 'react'
import { ChevronDown, ChevronRight, MessageSquare } from 'lucide-react'
import type { Draft } from '@/data/useSideDraft'
import type { MidYear, MyKpi, Side } from '@/data/midyear'
import { FOCUS_RING } from '@/lib/focus'
import { num } from '@/lib/progress'
import { pct } from '@/lib/weights'
import CountBadge from '@/components/ds/CountBadge'
import CommentThread from '@/components/midyear/CommentThread'
import SideBox from '@/components/midyear/SideBox'
import { WeightPill } from '@/components/template/TemplateKpiCards'

type Props = {
  b: MidYear; k: MyKpi; editing: Side | null; edit: Draft | null; errors: Record<string, string>
  canFile: Record<Side, boolean>; canComment: boolean; onDone: (b: MidYear) => void
  onAchievement: (v: string) => void; onLevel: (v: string) => void; onNote: (v: string) => void; onRubric: () => void
}

const chip = 'inline-flex h-6 items-center rounded-full bg-muted px-2.5 text-xs font-medium whitespace-nowrap'

/** One KPI at Mid-Year (brief INC-06 screen 4): code, name, weights, target, Cộng dồn / Automation chips; the progress
 *  bar (BR-17.4: the L1 box when the viewer may see it, else the employee box; numbers from the backend); the two sides
 *  next to each other; the comments of this KPI (BR-16.1), folded by default with their number as a badge. */
export default function KpiRating({ b, k, editing, edit, errors, canFile, canComment, onDone, onAchievement, onLevel, onNote, onRubric }: Props) {
  const [open, setOpen] = useState(k.comments.length > 0)
  const mine = editing === 'Employee' ? 'self' : editing === 'L1' ? 'l1' : null
  const live = mine && edit && (!k.bar || k.bar.source === mine) ? edit.hint : null
  const fill = live ? live.fill : k.bar?.fill
  const hidden = (side: Side) => (side === 'L1'
    ? (b.viewer === 'EMP' ? 'Hiện sau khi công bố' : 'L1 chưa Submit rating Mid-Year')
    : 'Nhân viên chưa Submit tự đánh giá Mid-Year')
  const Chevron = open ? ChevronDown : ChevronRight
  const box = (side: Side) => (
    <SideBox gsId={b.goal_sheet_id} k={k} side={side} data={side === 'Employee' ? k.self : k.l1} hidden={hidden(side)}
      edit={editing === side ? edit : null} error={editing === side ? errors[k.kpi_code] : undefined}
      canFile={canFile[side]} onDone={onDone} onAchievement={onAchievement} onLevel={onLevel} onNote={onNote} />
  )
  return (
    <li className="space-y-4 rounded-xl border bg-card p-5 shadow-xs">
      <div className="flex flex-wrap items-start gap-x-3 gap-y-2">
        <div className="min-w-0 flex-1">
          <div className="text-base font-semibold"><span className="font-mono text-sm text-muted-foreground">{k.kpi_code}</span> {k.kpi_name}</div>
          <div className="mt-1 flex flex-wrap items-center gap-2 text-sm text-muted-foreground">
            <span>Trọng số trong KRA</span><WeightPill value={k.weight_in_kra} />
            <span>· Hiệu lực {pct(k.effective_weight)} · Target <span className="tabular-nums text-foreground">{num(k.target)}</span>{k.unit ? ` ${k.unit}` : ''}</span>
          </div>
        </div>
        {k.cumulative === 'Y' && <span className={chip}>Cộng dồn trong năm</span>}
        <span className={chip}>{k.auto_rating === 'Y' ? 'Automation' : 'Manual'}</span>
        <button type="button" onClick={onRubric} className={`rounded-sm text-sm font-medium text-primary underline-offset-4 hover:underline ${FOCUS_RING}`}
          aria-label={`Xem rubric của ${k.kpi_code}`}>Xem rubric</button>
      </div>
      <div className="h-2 overflow-hidden rounded-full bg-muted" role="img"
        aria-label={fill === null || fill === undefined ? 'Chưa có achievement' : `Thanh progress ${num(fill)}% (${(live ? mine : k.bar?.source) === 'l1' ? 'theo ô của L1' : 'theo ô của nhân viên'})`}>
        {fill !== null && fill !== undefined && <div className="h-full rounded-full bg-tertiary" style={{ width: `${Math.min(fill, 150) / 1.5}%` }} />}
      </div>
      <div className="grid gap-4 md:grid-cols-2">{box('Employee')}{box('L1')}</div>
      <div className="border-t pt-3">
        <button type="button" aria-expanded={open} onClick={() => setOpen(!open)}
          className={`inline-flex items-center gap-1.5 rounded-sm text-sm font-medium ${FOCUS_RING}`}>
          <Chevron className="size-4" /><MessageSquare className="size-4" />Comment của {k.kpi_code}
          {k.comments.length > 0 && <CountBadge n={k.comments.length} />}
        </button>
        {open && <div className="mt-3"><CommentThread gsId={b.goal_sheet_id} kpi={k.kpi_code} items={k.comments} canWrite={canComment}
          onDone={onDone} label={`Comment của ${k.kpi_code}`} /></div>}
      </div>
    </li>
  )
}
