import { Link } from 'react-router'
import type { Template } from '@/data/templates'
import { requestLink } from '@/components/campus/RequestTable'
import DataTable from '@/components/ds/DataTable'
import ListPanel from '@/components/ds/ListPanel'
import { stampColumns } from '@/components/ds/Stamps'
import StatusBadge from '@/components/StatusBadge'

type Campus = Template['campuses'][number]

/** Tab "Campus": one status per campus for this template in the chosen cycle (BR-41.1, v19 one row per cycle,
 *  decision 0022 B2), the version of the bản gốc its bản đang dùng is
 *  built on, the bản đang dùng ("v1 + phần riêng (1)"; "—" before the first Apply, BR-40.2) and the request waiting. One table
 *  of PMS (`DataTable`, order … Tạo → Cập nhật → Status, CR-016). Campus HR sees only his own campus (docx 5.2 C). */
export default function TemplateCampuses({ t }: { t: Template }) {
  if (t.campuses.length === 0) {
    return <p className="text-sm text-muted-foreground">Chưa campus nào có template này trong {t.cycle ?? 'chu kỳ này'}. Publish thì mọi campus trong Cơ sở áp dụng nhận status New ở chu kỳ đang chạy; kích hoạt chu kỳ mới cũng vậy (BR-38.6, BR-40.7).</p>
  }
  return (
    <ListPanel>
      <DataTable<Campus> label="Campus dùng template" rows={t.campuses} paged={false} rowKey={(c) => c.org_code} columns={[
        { key: 'campus', header: 'Campus', cell: (c) => <>{c.org_name}<div className="font-mono text-xs text-muted-foreground">{c.org_code}</div></> },
        { key: 'cycle', header: 'Chu kỳ', width: '7rem', cell: (c) => <span className="font-mono text-sm">{c.cycle_code}</span> },
        { key: 'base', header: 'Global Version áp dụng', width: '7rem', align: 'center', cell: (c) => c.base_version != null
          ? <span className="tabular-nums">v{c.base_version}</span> : <span className="text-muted-foreground">—</span> },
        { key: 'current', header: 'Bản đang dùng', width: '11rem', cell: (c) => c.current
          ?? (c.carried ? <span className="text-muted-foreground">Mang sang: {c.carried}</span> : <span className="text-muted-foreground">—</span>) },
        { key: 'req', header: 'Yêu cầu chờ', width: '8rem', cell: (c) => (c.pending_request
          ? <Link to={requestLink(c.pending_request)} className="font-mono text-primary hover:underline">{c.pending_request}</Link>
          : <span className="text-muted-foreground">—</span>) },
        ...stampColumns<Campus>(),
        { key: 'status', header: 'Status', width: '10rem', cell: (c) => <StatusBadge entity="Campus Template" status={c.status} /> },
      ]} />
    </ListPanel>
  )
}
