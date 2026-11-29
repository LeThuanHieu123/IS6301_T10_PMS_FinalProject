import { errorText } from '@/data/api'
import { useTemplateHistory } from '@/data/templates'
import { fmt } from '@/lib/format'
import { Skeleton } from '@/components/ui/skeleton'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

/** Tab History of a template (Menu_Structure 2.2, DR-51), as the backend gives it for the role: Corporate HR, the bản gốc
 *  (one row per published version with what changed against the version before, Old → New; create / revoke with the
 *  reason); Campus HR (`campus`), the bản đang dùng of his campus (each change with Old → New, and "Nhận version vN").
 *  Requests are in tab Yêu cầu sửa đổi of the list. Dates are system dates, newest first. */
export default function TemplateHistory({ code, campus }: { code: string; campus?: string }) {
  const h = useTemplateHistory(code)
  if (h.isLoading) return <div className="space-y-2">{[0, 1, 2].map((i) => <Skeleton key={i} className="h-10 w-full" />)}</div>
  if (h.isError) return <p className="text-sm text-destructive">Không tải được History: {errorText(h.error)}</p>
  const rows = [...(h.data ?? [])].reverse()
  if (!rows.length) return <p className="text-sm text-muted-foreground">{campus ? `Bản đang dùng của ${campus} chưa đổi lần nào.` : 'Chưa có version publish hay sự kiện nào (template mẫu nạp ở Draft).'}</p>
  return (
    <Table>
      <TableHeader>
        <TableRow><TableHead>Ngày</TableHead><TableHead>Version</TableHead><TableHead>Người làm</TableHead><TableHead>Sự kiện / lý do</TableHead><TableHead>Thay đổi (Old → New)</TableHead></TableRow>
      </TableHeader>
      <TableBody>
        {rows.map((r, i) => (
          <TableRow key={i} className="align-top">
            <TableCell className="tabular-nums">{fmt(r.biz_date)}</TableCell>
            <TableCell className="tabular-nums">{r.version ? `v${r.version}` : '—'}</TableCell>
            <TableCell className="whitespace-normal">{r.by}</TableCell>
            <TableCell className="whitespace-normal">{r.event}{r.reason && <div className="text-xs text-muted-foreground">Lý do: {r.reason}</div>}</TableCell>
            <TableCell className="whitespace-normal">
              {r.changes.length === 0
                ? <span className="text-muted-foreground">—</span>
                : (
                  <ul className="space-y-0.5">
                    {r.changes.map((c) => (
                      <li key={c.item}><span className="text-muted-foreground">{c.item}:</span> {c.old ?? '—'} → <span className="font-medium">{c.new ?? '—'}</span></li>
                    ))}
                  </ul>
                )}
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  )
}
