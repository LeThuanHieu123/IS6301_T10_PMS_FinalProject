import { useState } from 'react'
import { ChevronDown, ChevronRight } from 'lucide-react'
import type { RequestDetail } from '@/data/campus'
import { FOCUS_RING } from '@/lib/focus'
import { CHANGED_FRAME, ChangeChip, ChangeDot } from '@/components/campus/ChangeNote'
import RubricGrid from '@/components/template/RubricGrid'

const CHUNG = 'rubric-chung'

/** Tab "Rubric" of a campus request (CR-018, decision 0018 B4), like the tab of a template, read only. Left: rubric chung,
 *  then each KPI by KRA, a dot on the rubrics the request changes. Right: the rubric of the proposal; a changed one is
 *  framed with New (đề xuất) on top and Old (bản gốc of the Global Version áp dụng) under it, which folds. Opens on the first
 *  changed rubric. */
export default function RequestRubrics({ r }: { r: RequestDetail }) {
  const t = r.template
  const lines = t.kras.flatMap((k) => k.kpis)
  const first = lines.find((p) => p.rubric_change)?.kpi_code ?? (t.rubric_chung ? CHUNG : lines[0]?.kpi_code ?? '')
  const [code, setCode] = useState(first)
  const [showOld, setShowOld] = useState(true)
  const kpi = lines.find((p) => p.kpi_code === code)
  const ch = kpi?.rubric_change
  const Chevron = showOld ? ChevronDown : ChevronRight
  const item = (key: string, label: string, changed: boolean) => (
    <button key={key} type="button" aria-current={key === code || undefined} onClick={() => setCode(key)}
      className={`flex w-full items-center justify-between gap-2 rounded-lg px-2 py-1.5 text-left text-sm hover:bg-accent ${FOCUS_RING} ${key === code ? 'bg-primary/10 font-semibold text-primary' : ''}`}>
      <span className={key === CHUNG ? '' : 'font-mono text-xs'}>{label}</span>{changed && <ChangeDot />}
    </button>
  )
  return (
    <div className="grid gap-4 lg:grid-cols-[15rem_1fr]">
      <nav aria-label={`Rubric trong ${r.req_code}`} className="space-y-3">
        {t.rubric_chung && <div>{item(CHUNG, 'Rubric chung', false)}</div>}
        {t.kras.map((k) => (
          <div key={k.kra_code}>
            <div className="px-2 pb-1 text-xs font-semibold text-muted-foreground">{k.kra_code} {k.kra_name}</div>
            {k.kpis.map((p) => item(p.kpi_code, p.kpi_code, !!p.rubric_change))}
          </div>
        ))}
      </nav>
      {!kpi ? (
        t.rubric_chung && (
          <section aria-label="Rubric chung" className="space-y-3 rounded-xl border bg-card p-5">
            <h3 className="text-base font-semibold">Rubric chung của {r.template_code}</h3>
            <p className="text-sm text-muted-foreground">Campus không đề xuất rubric chung; KPI còn Default theo nó.</p>
            <RubricGrid rubric={t.rubric_chung.rubric} progressType="Percentage" />
          </section>
        )
      ) : (
        <section aria-label={`Rubric ${kpi.kpi_code}`} className={`space-y-4 rounded-xl border bg-card p-5 ${ch ? CHANGED_FRAME : ''}`}>
          <div className="flex flex-wrap items-center gap-2">
            <h3 className="text-base font-semibold">{kpi.kpi_code} · {kpi.kpi_name}</h3>
            {ch && <ChangeChip />}
            {ch?.note && <span className="text-sm text-muted-foreground">{ch.note}</span>}
          </div>
          <p className="text-sm text-muted-foreground">{kpi.progress_type} · {kpi.direction} · target {kpi.target ?? '—'} {kpi.unit ?? ''}</p>
          {ch && <h4 className="text-sm font-semibold text-tertiary">New (đề xuất của {r.org_code})</h4>}
          <RubricGrid rubric={kpi.rubric} progressType={kpi.progress_type} unit={kpi.unit} />
          {ch?.rubric_old && (
            <div className="space-y-2 border-t pt-3">
              <button type="button" aria-expanded={showOld} onClick={() => setShowOld(!showOld)}
                className={`inline-flex items-center gap-1 rounded-sm text-sm font-semibold text-muted-foreground hover:text-foreground ${FOCUS_RING}`}>
                Old (bản gốc v{r.base_version})<Chevron className="size-4" aria-hidden />
              </button>
              {showOld && <RubricGrid rubric={ch.rubric_old} progressType={kpi.progress_type} unit={kpi.unit} />}
            </div>
          )}
          {ch?.reject_reason && <p className="text-sm text-destructive">Lý do từ chối dòng này: {ch.reject_reason}</p>}
        </section>
      )}
    </div>
  )
}
