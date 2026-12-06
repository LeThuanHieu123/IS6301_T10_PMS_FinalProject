import { errorText } from '@/data/api'
import { type ChartNode, usePanel } from '@/data/org'
import StatusBadge from '@/components/StatusBadge'
import FieldList from '@/components/ds/FieldList'
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from '@/components/ui/sheet'

type Ref = { emp_code: string | null; full_name: string | null; label?: string | null } | null | undefined

const show = (r: Ref) => (r ? r.label ?? `${r.full_name} (${r.emp_code})` : '—')

/** Panel when clicking a card on the org chart (docx 3.1). Fields of 7.1 only: e-mail, functional manager,
 *  category and account are in 7.2. Backup resource comes from HRMS, read only (BR-45.1).
 *  Direct report: the number on the card, counted by the backend (CR-002, row "Chi tiết một người"). */
export default function PersonPanel({ node, onClose }: { node: ChartNode | null; onClose: () => void }) {
  const code = node?.kind === 'person' ? node.emp_code : null
  const panel = usePanel(code)
  const p = panel.data
  return (
    <Sheet open={!!node} onOpenChange={(o) => !o && onClose()}>
      <SheetContent className="gap-0 p-0 sm:max-w-md">
        <SheetHeader className="border-b px-6 py-5 pr-14">
          <SheetTitle className="text-lg font-semibold">{node?.kind === 'vacancy' ? 'Vị trí trống' : p?.full_name ?? node?.full_name}</SheetTitle>
          <SheetDescription>Dữ liệu từ HRMS, PMS chỉ xem.</SheetDescription>
        </SheetHeader>
        <div className="flex-1 overflow-y-auto px-6 py-5 text-sm">
          {node?.kind === 'vacancy' && (
            <FieldList narrow rows={[
              ['Vị trí', node.designation], ['Department', node.dept_name], ['Trạng thái', node.label ?? ''],
              ['Backup resource', node.backup ? `${node.backup.full_name} (${node.backup.emp_code})${node.backup.usable ? '' : ' · chưa có tài khoản PMS dùng được'}` : '—'],
              ['Direct report', node.direct_report_count],
            ]} />
          )}
          {code && panel.isError && <p className="text-destructive">{errorText(panel.error)}</p>}
          {p && (
            <FieldList narrow rows={[
              ['Mã', p.emp_code], ['Họ tên', p.full_name], ['Đơn vị', `${p.org_name} (${p.org_code})`], ['Department', p.dept_name],
              ['Designation', p.designation], ['Reports To (L1)', show(p.reports_to)], ['Backup resource', show(p.backup)],
              ['Direct report', node?.direct_report_count ?? 0], ['Trạng thái', <StatusBadge key="s" status={p.status} />],
            ]} />
          )}
        </div>
      </SheetContent>
    </Sheet>
  )
}
