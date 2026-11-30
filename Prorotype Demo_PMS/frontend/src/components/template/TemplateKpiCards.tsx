import type { ReactNode } from 'react'
import { Link, useNavigate } from 'react-router'
import type { KpiLine } from '@/data/templates'
import { FOCUS_RING } from '@/lib/focus'
import { openOnDouble } from '@/lib/openRow'
import { pct } from '@/lib/weights'
import RichText from '@/components/ds/RichText'
import RowActions from '@/components/ds/RowActions'
import StatusBadge from '@/components/StatusBadge'
import CampusMark from '@/components/campus/CampusMark'
import ChangeNote, { CHANGED_FRAME, ChangeChip } from '@/components/campus/ChangeNote'

type Props = { kpis: KpiLine[]; onRubric: (k: KpiLine) => void; onActivate: (k: KpiLine) => void; org?: string | null }

function Fact({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="min-w-0">
      <dt className="text-sm text-muted-foreground">{label}</dt>
      <dd className="mt-1 truncate text-value text-foreground">{children}</dd>
    </div>
  )
}

/** A weight as a round pill, like the sample UI ("40%"). */
export function WeightPill({ value }: { value: number }) {
  return <span className="inline-flex h-7 min-w-14 items-center justify-center rounded-full border border-primary/40 px-2.5 text-sm font-medium text-primary tabular-nums">{pct(value)}</span>
}

/** The KPI of one KRA of a template as cards, 2 per row (CR-015 mục 6, same card as 2.1): name (opens the KPI page),
 *  status, ⋮ (Xem chi tiết; Kích hoạt for a Draft KPI, Publish needs every KPI Active), description in 2 lines, then
 *  Mã KPI, Trọng số trong KRA, Target, Hiệu lực (= trọng số KRA × trọng số KPI, BR-03.2), Cách đo, Auto Rating and the
 *  rubric line with "Xem" (the 10 levels of this KPI, read only). On the page of a campus request (CR-018) a KPI the
 *  request changes is framed, with its New / Old under the card (`change`, `rubric_change`). */
export default function TemplateKpiCards({ kpis, onRubric, onActivate, org }: Props) {
  const navigate = useNavigate()
  if (kpis.length === 0) return <p className="text-sm text-muted-foreground">KRA này chưa có KPI nào trong template.</p>
  return (
    <ul className="grid gap-4 lg:grid-cols-2" aria-label="KPI của KRA trong template">
      {kpis.map((k) => (
        <li key={k.kpi_code} className={`flex flex-col gap-3 rounded-xl border bg-card p-5 shadow-xs ${k.change || k.rubric_change ? CHANGED_FRAME : ''}`}
          onDoubleClick={openOnDouble(() => navigate(`/library/kpi/${k.kpi_code}`))}>
          <div className="flex items-start gap-3">
            <Link to={`/library/kpi/${k.kpi_code}`} className={`min-w-0 flex-1 rounded-sm text-base font-semibold hover:text-primary ${FOCUS_RING}`}>{k.kpi_name}</Link>
            <CampusMark org={org} own={k.campus_part} changed={k.changed} />
            {(k.change || k.rubric_change) && <ChangeChip />}
            <StatusBadge entity="KPI" status={k.kpi_status} />
            <RowActions label={k.kpi_code} detail={`/library/kpi/${k.kpi_code}`}
              actions={k.kpi_actions.includes('activate') ? [{ key: 'activate', label: 'Kích hoạt', onClick: () => onActivate(k) }] : []} />
          </div>
          <RichText value={k.description} lines={2} className="min-h-10 text-sm text-muted-foreground" />
          <dl className="grid grid-cols-3 gap-x-4 gap-y-3 border-t pt-3">
            <Fact label="Mã KPI"><span className="font-mono">{k.kpi_code}</span></Fact>
            <Fact label="Trọng số trong KRA"><WeightPill value={k.weight_in_kra} /></Fact>
            <Fact label="Target"><span className="tabular-nums">{k.target ?? '—'}</span>{k.unit && <span className="text-muted-foreground"> {k.unit}</span>}</Fact>
            <Fact label="Trọng số hiệu lực"><span className="tabular-nums">{pct(k.effective_weight)}</span></Fact>
            <Fact label="Cách đo">{k.progress_type}</Fact>
            <Fact label="Auto Rating">{k.auto_rating === 'Y' ? 'Automation' : 'Manual'}</Fact>
          </dl>
          <div className="flex items-center gap-3 border-t pt-3">
            <span className="text-sm text-muted-foreground">Rubric</span>
            <span className="text-value">{org && k.rubric_campus ? `Riêng ${org}` : k.rubric_status === 'Default' ? 'Theo rubric chung' : 'Đã sửa riêng'}</span>
            <button type="button" onClick={() => onRubric(k)} className={`ml-auto rounded-sm text-sm font-medium text-primary underline-offset-4 hover:underline ${FOCUS_RING}`}
              aria-label={`Xem rubric của ${k.kpi_code}`}>Xem</button>
          </div>
          {k.change && <ChangeNote change={k.change} />}
          {k.rubric_change && <ChangeNote change={k.rubric_change} />}
        </li>
      ))}
    </ul>
  )
}
