import type { ReactNode } from 'react'
import { Link, useNavigate } from 'react-router'
import { ArrowDown, ArrowUp, Plus } from 'lucide-react'
import type { KpiRow } from '@/data/library'
import { FOCUS_RING } from '@/lib/focus'
import { openOnDouble } from '@/lib/openRow'
import { stampText } from '@/lib/stamps'
import RichText from '@/components/ds/RichText'
import RowActions, { type RowAction } from '@/components/ds/RowActions'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'

type Props = {
  kpis: KpiRow[]
  canCreate: boolean
  onNew: () => void
  onEdit: (k: KpiRow) => void
  onStatus: (k: KpiRow, to: 'activate' | 'inactivate') => void
}

function Fact({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="min-w-0">
      <dt className="text-sm text-muted-foreground">{label}</dt>
      <dd className="mt-1 truncate text-value text-foreground">{children}</dd>
    </div>
  )
}

/** The KPI of one KRA as cards, 2 per row, under the opened KRA of 2.1 (CR-013 mục 2, like the sample UI). Each card:
 *  name (opens the KPI page), status badge, ⋮ (Xem chi tiết, Sửa, Kích hoạt / Hủy kích hoạt from allowed_actions),
 *  description in 2 lines (letters only), 6 facts and a last line Tạo · Cập nhật (CR-015 mục 3). "Tạo KPI" at the end makes a KPI in this KRA.
 *  Double-click on a card opens the KPI page like Xem chi tiết (decision 0027 B4). */
export default function KpiCards({ kpis, canCreate, onNew, onEdit, onStatus }: Props) {
  const navigate = useNavigate()
  const actions = (k: KpiRow): RowAction[] => [
    ...(k.allowed_actions.includes('edit') ? [{ key: 'edit', label: 'Sửa', onClick: () => onEdit(k) }] : []),
    ...(k.allowed_actions.includes('activate') ? [{ key: 'activate', label: 'Kích hoạt', onClick: () => onStatus(k, 'activate') }] : []),
    ...(k.allowed_actions.includes('inactivate') ? [{ key: 'inactivate', label: 'Hủy kích hoạt', onClick: () => onStatus(k, 'inactivate') }] : []),
  ]
  return (
    <div className="space-y-4">
      {kpis.length === 0
        ? <p className="text-sm text-muted-foreground">Chưa có KPI nào trong KRA này.</p>
        : (
          <ul className="grid gap-4 lg:grid-cols-2" aria-label="KPI của KRA">
            {kpis.map((k) => (
              <li key={k.kpi_code} className="flex flex-col gap-3 rounded-xl border bg-card p-5 shadow-xs" onDoubleClick={openOnDouble(() => navigate(`/library/kpi/${k.kpi_code}`))}>
                <div className="flex items-start gap-3">
                  <Link to={`/library/kpi/${k.kpi_code}`} className={`min-w-0 flex-1 rounded-sm text-base font-semibold hover:text-primary ${FOCUS_RING}`}>{k.kpi_name}</Link>
                  <StatusBadge entity="KPI" status={k.status} />
                  <RowActions label={k.kpi_code} detail={`/library/kpi/${k.kpi_code}`} actions={actions(k)} />
                </div>
                <RichText value={k.description} lines={2} className="min-h-10 text-sm text-muted-foreground" />
                <dl className="grid grid-cols-3 gap-x-4 gap-y-3 border-t pt-3">
                  <Fact label="Mã KPI"><span className="font-mono">{k.kpi_code}</span></Fact>
                  <Fact label="Target"><span className="tabular-nums">{k.target}</span>{k.unit && <span className="text-muted-foreground"> {k.unit}</span>}</Fact>
                  <Fact label="Cách đo">{k.progress_type}</Fact>
                  <Fact label="Chiều tốt">
                    <span className="inline-flex items-center gap-1" title={k.direction === 'Lower' ? 'Càng thấp càng tốt' : 'Càng cao càng tốt'}>
                      {k.direction === 'Lower' ? <ArrowDown className="size-3.5" aria-hidden /> : <ArrowUp className="size-3.5" aria-hidden />}{k.direction}
                    </span>
                  </Fact>
                  <Fact label="Cộng dồn">{k.cumulative}</Fact>
                  <Fact label="Auto Rating">{k.achievement_input}</Fact>
                </dl>
                <p className="border-t pt-2.5 text-xs text-muted-foreground">Tạo {stampText(k.created)} · Cập nhật {stampText(k.updated)}</p>
              </li>
            ))}
          </ul>
        )}
      {canCreate && <Button onClick={onNew}><Plus className="size-4" />Tạo KPI</Button>}
    </div>
  )
}
