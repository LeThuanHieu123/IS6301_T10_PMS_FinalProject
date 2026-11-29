import { usePolicyHistory } from '@/data/policies'
import { errorText } from '@/data/api'
import { fmt } from '@/lib/format'
import { Skeleton } from '@/components/ui/skeleton'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

const show = (v: unknown) => {
  if (v === null || v === undefined || v === '') return '—'
  if (Array.isArray(v)) return v.join(', ')
  if (typeof v === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(v)) return fmt(v)
  return String(v)
}

/** Tab History of a policy (BR-35.9): one row per saved version with its reason and the fields that changed
 *  (Old → New), and one row per switch on / off (an event, no version). Dates are system dates. */
export default function PolicyHistory({ code }: { code: string }) {
  const h = usePolicyHistory(code)
  if (h.isLoading) return <div className="space-y-2">{[0, 1, 2].map((i) => <Skeleton key={i} className="h-10 w-full" />)}</div>
  if (h.isError) return <p className="text-sm text-destructive">Không tải được History: {errorText(h.error)}</p>
  const rows = [...(h.data ?? [])].reverse()
  return (
    <Table>
      <TableHeader>
        <TableRow><TableHead>Ngày</TableHead><TableHead>Version</TableHead><TableHead>Người làm</TableHead><TableHead>Lý do / sự kiện</TableHead><TableHead>Thay đổi (Old → New)</TableHead></TableRow>
      </TableHeader>
      <TableBody>
        {rows.map((r, i) => (
          <TableRow key={i} className="align-top">
            <TableCell className="tabular-nums">{fmt(r.biz_date)}</TableCell>
            <TableCell className="tabular-nums">{r.version ? `v${r.version}` : '—'}</TableCell>
            <TableCell className="whitespace-normal">{r.by}</TableCell>
            <TableCell className="whitespace-normal">{r.kind === 'event' ? <span className="text-muted-foreground">{r.event}</span> : r.reason}</TableCell>
            <TableCell className="whitespace-normal">
              {r.changes.length === 0 ? <span className="text-muted-foreground">{r.kind === 'version' && r.version === 1 ? 'Bản đầu tiên' : '—'}</span> : (
                <ul className="space-y-0.5">
                  {r.changes.map((c) => (
                    <li key={c.field}><span className="text-muted-foreground">{c.label}:</span> {show(c.old)} → <span className="font-medium">{show(c.new)}</span></li>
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
