import { Link, useNavigate } from 'react-router'
import type { RequestRow } from '@/data/campus'
import { FOCUS_RING } from '@/lib/focus'
import DataTable from '@/components/ds/DataTable'
import RowActions from '@/components/ds/RowActions'
import { stampColumns } from '@/components/ds/Stamps'
import StatusBadge from '@/components/StatusBadge'

type Props = { rows: RequestRow[]; label: string; resetKey?: string; paged?: boolean; nested?: boolean }

export const requestLink = (code: string) => `/library/requests/${code}`

/** Requests of the campuses (docx 5.2 C, tab "Yêu cầu sửa đổi", CR-018), one table of PMS (CR-016): # | Yêu cầu (code;
 *  template under it unless `nested` under its template row) | Campus | Global Version áp dụng | Số thay đổi | Tạo (người gửi, ngày
 *  gửi) | Cập nhật | Status of the request (Campus Request) | Thao tác. ⋮ = Xem chi tiết, then Duyệt / Từ chối when the
 *  backend allows: both open the request page, where the confirm box (Duyệt) or the drawer with the reasons (Từ chối,
 *  BR-11.1) asks the rest. */
export default function RequestTable({ rows, label, resetKey, paged = true, nested = false }: Props) {
  const navigate = useNavigate()
  return (
    <DataTable<RequestRow> label={label} rows={rows} rowKey={(r) => r.req_code} resetKey={resetKey} paged={paged} onOpen={(r) => navigate(requestLink(r.req_code))}
      columns={[
        { key: 'req', header: 'Yêu cầu', cell: (r) => (
          <>
            <Link to={requestLink(r.req_code)} className={`rounded-sm font-mono font-medium text-foreground hover:text-primary ${FOCUS_RING}`}>{r.req_code}</Link>
            {!nested && <div className="text-xs text-muted-foreground">{r.template_code} · {r.template_name}</div>}
          </>
        ) },
        { key: 'campus', header: 'Campus', width: '7rem', cell: (r) => <span title={r.org_name} className="font-mono">{r.org_code}</span> },
        { key: 'base', header: 'Global Version áp dụng', width: '7rem', align: 'center', cell: (r) => <span className="tabular-nums">v{r.base_version}</span> },
        { key: 'lines', header: 'Số thay đổi', width: '7rem', align: 'center', cell: (r) => <span className="tabular-nums">{r.change_count}</span> },
        ...stampColumns<RequestRow>(),
        { key: 'status', header: 'Status', width: '10rem', cell: (r) => <StatusBadge entity="Campus Request" status={r.status} /> },
      ]}
      actions={(r) => (
        <RowActions label={r.req_code} detail={requestLink(r.req_code)} actions={[
          ...(r.allowed_actions.includes('approve') ? [{ key: 'approve', label: 'Duyệt', onClick: () => navigate(`${requestLink(r.req_code)}?act=approve`) }] : []),
          ...(r.allowed_actions.includes('reject') ? [{ key: 'reject', label: 'Từ chối', onClick: () => navigate(`${requestLink(r.req_code)}?act=reject`) }] : []),
        ]} />
      )} />
  )
}
