import type { Draft } from '@/data/useSideDraft'
import type { MidYear, MyKpi, Side } from '@/data/midyear'
import { FOCUS_RING } from '@/lib/focus'
import { pct } from '@/lib/weights'
import ClampText from '@/components/ClampText'
import CollapseFrame from '@/components/ds/CollapseFrame'
import Labeled from '@/components/ds/Labeled'
import RichText from '@/components/ds/RichText'
import StatusBadge from '@/components/StatusBadge'
import KpiNumbers from '@/components/midyear/KpiNumbers'
import KpiProgress from '@/components/midyear/KpiProgress'
import { SideEditor, SideReadOnly } from '@/components/midyear/SideBlock'
import { WeightPill } from '@/components/template/TemplateKpiCards'

type Props = {
  b: MidYear; k: MyKpi; editing: Side | null; edit: Draft | null; error?: string; canFile: boolean
  open: boolean; onToggle: () => void; onDone: (b: MidYear) => void; onRubric: () => void
  onAchievement: (v: string) => void; onLevel: (v: string) => void; onNote: (v: string) => void
}

const chip = 'inline-flex h-6 items-center rounded-full bg-muted px-2.5 text-xs font-medium whitespace-nowrap'
const Bar = () => <span aria-hidden className="h-5 w-px bg-border" />

/** The frame "KPI" of the KPI drawer, open at first (CR-026 mục F, decision 0028 B1: one group per line, label above value).
 *  From the top: the name (17 px, bold); the line code │ Trọng số trong KRA │ Trọng số hiệu lực; the chips; the description
 *  (3 lines, "Xem thêm" only when it is cut); a rule; Target │ Achievement (Emp.) │ Achievement (Manager); Progress; the
 *  rubric (Default / Customized, "Xem"); a rule; then the two blocks of rating, the side being rated first. */
export default function KpiFrame({ b, k, editing, edit, error, canFile, open, onToggle, onDone, onRubric, onAchievement, onLevel, onNote }: Props) {
  const other: Side = editing === 'Employee' ? 'L1' : 'Employee'
  const sideData = (s: Side) => (s === 'Employee' ? k.self : k.l1)
  return (
    <CollapseFrame title="KPI" hint={k.kpi_name} open={open} onToggle={onToggle}>
      <h3 className="text-[17px] leading-snug font-semibold">{k.kpi_name}</h3>
      <div className="flex flex-wrap items-center gap-x-5 gap-y-3">
        <span className="font-mono text-sm">{k.kpi_code}</span><Bar />
        <span className="flex items-center gap-2"><span className="text-sm text-muted-foreground">Trọng số trong KRA</span><WeightPill value={k.weight_in_kra} /></span><Bar />
        <span className="flex items-center gap-2"><span className="text-sm text-muted-foreground">Trọng số hiệu lực</span><span className="text-value tabular-nums">{pct(k.effective_weight)}</span></span>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        {k.cumulative === 'Y' && <span className={chip}>Cộng dồn trong năm</span>}
        <span className={chip}>{k.auto_rating === 'Y' ? 'Automation' : 'Manual'}</span>
      </div>
      <ClampText resetKey={k.kpi_code} className="text-sm text-muted-foreground"><RichText value={k.description} /></ClampText>
      <hr />
      <KpiNumbers b={b} k={k} editing={editing} edit={edit} error={error} onAchievement={onAchievement} />
      <KpiProgress k={k} editing={editing} edit={edit} />
      <Labeled label="Rubric đánh giá">
        <div className="flex items-center justify-between gap-3">
          <StatusBadge entity="Rubric" status={k.rubric_status} />
          <button type="button" onClick={onRubric} aria-label={`Xem rubric của ${k.kpi_code}`} className={`rounded-sm text-sm font-medium text-primary hover:underline ${FOCUS_RING}`}>Xem</button>
        </div>
      </Labeled>
      <hr />
      <div className="space-y-5">
        {editing && edit && <SideEditor b={b} k={k} side={editing} edit={edit} error={error} canFile={canFile} onLevel={onLevel} onNote={onNote} onDone={onDone} />}
        {editing
          ? <SideReadOnly b={b} k={k} side={other} data={sideData(other)} />
          : <><SideReadOnly b={b} k={k} side="Employee" data={k.self} /><SideReadOnly b={b} k={k} side="L1" data={k.l1} /></>}
      </div>
    </CollapseFrame>
  )
}
