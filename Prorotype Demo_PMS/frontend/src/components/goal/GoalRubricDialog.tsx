import { useEffect, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { ChevronDown, ChevronRight } from 'lucide-react'
import { markRubricViewed, type GoalKpi } from '@/data/goals'
import { FOCUS_RING } from '@/lib/focus'
import RubricGrid from '@/components/template/RubricGrid'
import { ChangeChip } from '@/components/campus/ChangeNote'
import { Dialog, DialogBody, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog'

type Props = { gsId: string; kpi: GoalKpi | null; owner: boolean; onClose: () => void }

/** "Xem rubric" of a KPI of a goal sheet (SP4 View Rubric for each KPI, docx 4.6): the 10 levels copied at assignment.
 *  When the employee himself opens it, the backend records it (BR-15.1: Submit turns on once every KPI was opened).
 *  After a re-apply that changed this rubric: New on top, Old (before the re-apply) folds under it. */
export default function GoalRubricDialog({ gsId, kpi, owner, onClose }: Props) {
  const qc = useQueryClient()
  const [showOld, setShowOld] = useState(true)
  useEffect(() => {
    if (!kpi || !owner || kpi.viewed) return
    markRubricViewed(gsId, kpi.kpi_code).then(() => qc.invalidateQueries({ queryKey: ['goal-sheet', gsId] }))
  }, [kpi, owner, gsId, qc])
  const old = kpi?.change?.kinds.includes('Rubric') ? kpi.change.old : null
  const Chevron = showOld ? ChevronDown : ChevronRight
  return (
    <Dialog open={!!kpi} onOpenChange={(o) => !o && onClose()}>
      <DialogContent className="sm:max-w-4xl">
        {kpi && (
          <>
            <DialogHeader>
              <DialogTitle className="flex flex-wrap items-center gap-2">Rubric của {kpi.kpi_code} · {kpi.kpi_name}{old && <ChangeChip />}</DialogTitle>
              <DialogDescription>
                Cách đo {kpi.progress_type}{kpi.progress_type === 'Number' ? `, target ${kpi.target}${kpi.unit ? ` ${kpi.unit}` : ''}` : ` (% so với target ${kpi.target}${kpi.unit ? ` ${kpi.unit}` : ''})`}
                , chiều tốt {kpi.direction}. Bản chụp lúc giao goal sheet, không đổi khi template đổi.
              </DialogDescription>
            </DialogHeader>
            <DialogBody>
              {old && <div className="text-xs font-semibold text-tertiary">New (sau khi áp lại)</div>}
              <RubricGrid rubric={kpi.rubric} progressType={kpi.progress_type} unit={kpi.unit} plain />
              {old && (
                <div className="space-y-2">
                  <button type="button" aria-expanded={showOld} onClick={() => setShowOld(!showOld)}
                    className={`inline-flex items-center gap-1 rounded-sm text-xs font-semibold text-muted-foreground hover:text-foreground ${FOCUS_RING}`}>
                    Old (trước khi áp lại)<Chevron className="size-3.5" aria-hidden />
                  </button>
                  {showOld && <RubricGrid rubric={old.rubric} progressType={old.progress_type} unit={old.unit} plain />}
                </div>
              )}
            </DialogBody>
          </>
        )}
      </DialogContent>
    </Dialog>
  )
}
