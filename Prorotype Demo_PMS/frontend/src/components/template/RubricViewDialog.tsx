import type { KpiLine } from '@/data/templates'
import RubricGrid from '@/components/template/RubricGrid'
import { Dialog, DialogBody, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog'

/** "Xem" on a KPI card of the tab KRA & KPI (CR-015 mục 6): the 10 levels of that KPI's rubric in this template, read
 *  only. Editing stays in the tab Rubric (Corporate HR, template Draft / Revoked). */
export default function RubricViewDialog({ kpi, onClose }: { kpi: KpiLine | null; onClose: () => void }) {
  return (
    <Dialog open={!!kpi} onOpenChange={(o) => !o && onClose()}>
      <DialogContent className="sm:max-w-4xl">
        {kpi && (
          <>
            <DialogHeader>
              <DialogTitle>Rubric của {kpi.kpi_code} · {kpi.kpi_name}</DialogTitle>
              <DialogDescription>
                {kpi.rubric_status === 'Default' ? 'Theo rubric chung của template' : 'Đã sửa riêng cho KPI này'} · cách đo {kpi.progress_type}
                {kpi.progress_type === 'Number' ? `, target ${kpi.target ?? '—'}${kpi.unit ? ` ${kpi.unit}` : ''}` : ' (% so với target)'}. Sửa ở tab Rubric.
              </DialogDescription>
            </DialogHeader>
            <DialogBody><RubricGrid rubric={kpi.rubric} progressType={kpi.progress_type} unit={kpi.unit} /></DialogBody>
          </>
        )}
      </DialogContent>
    </Dialog>
  )
}
