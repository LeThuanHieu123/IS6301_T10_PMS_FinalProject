import type { YearEndScore } from '@/data/yearend'
import ListPanel from '@/components/ds/ListPanel'
import LevelChip from '@/components/midyear/LevelChip'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

/** Four digits, as the backend keeps six (ADR-09): 7.758 → "7.7580". */
const n4 = (v: number) => v.toFixed(4)

/** "Điểm Year-End trước chuẩn hóa" (BR-20, BR-21, PM-31; brief INC-07 "INC-7b"): one row per KRA (self, L1, KRA score and its
 *  level), then the self total, the L1 total and the score before normalization with its level. Every number and level comes
 *  from the backend engine; shown to the person rating, Campus HR and Corporate HR once the L1 submitted, never the employee. */
export default function ScoreSummary({ s }: { s: YearEndScore }) {
  return (
    <section aria-label="Điểm Year-End trước chuẩn hóa" className="space-y-2">
      <h3 className="text-base font-semibold">Điểm Year-End trước chuẩn hóa</h3>
      <ListPanel>
        <Table aria-label="Điểm theo KRA" bare>
          <TableHeader>
            <TableRow><TableHead>KRA</TableHead><TableHead className="w-24 text-right">Trọng số</TableHead>
              <TableHead className="w-28 text-right">Tự đánh giá</TableHead><TableHead className="w-28 text-right">L1</TableHead>
              <TableHead className="w-32 text-right">Điểm KRA</TableHead><TableHead className="w-20 text-center">Mức</TableHead></TableRow>
          </TableHeader>
          <TableBody>
            {s.kras.map((k) => (
              <TableRow key={k.kra_code}>
                <TableCell className="whitespace-normal"><span className="font-medium">{k.kra_name}</span><div className="font-mono text-xs text-muted-foreground">{k.kra_code}</div></TableCell>
                <TableCell className="text-right tabular-nums">{k.kra_weight}%</TableCell>
                <TableCell className="text-right tabular-nums">{n4(k.self)}</TableCell>
                <TableCell className="text-right tabular-nums">{n4(k.l1)}</TableCell>
                <TableCell className="text-right font-medium tabular-nums">{n4(k.score)}</TableCell>
                <TableCell className="text-center"><LevelChip code={k.level} /></TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </ListPanel>
      <dl className="grid gap-3 sm:grid-cols-3">
        <div className="rounded-lg border px-4 py-3"><dt className="text-sm text-muted-foreground">Điểm tự đánh giá tổng</dt>
          <dd className="mt-1 flex items-center gap-2 text-lg font-semibold tabular-nums">{n4(s.self_total)}<LevelChip code={s.self_level} /></dd></div>
        <div className="rounded-lg border px-4 py-3"><dt className="text-sm text-muted-foreground">Điểm L1 tổng</dt>
          <dd className="mt-1 flex items-center gap-2 text-lg font-semibold tabular-nums">{n4(s.l1_total)}<LevelChip code={s.l1_level} /></dd></div>
        <div className="rounded-lg border border-primary/40 bg-primary/5 px-4 py-3"><dt className="text-sm text-muted-foreground">
          Year-End trước chuẩn hóa ({s.self_weight}% tự đánh giá · {s.l1_weight}% L1)</dt>
          <dd className="mt-1 flex items-center gap-2 text-lg font-semibold tabular-nums">{n4(s.total)}<LevelChip code={s.level} /></dd></div>
      </dl>
      <p className="text-sm text-muted-foreground">Điểm tổng cộng từ số lẻ, không từ điểm KRA đã làm tròn; mức = điểm làm tròn half-up (7.49 → 2B, 7.50 → 2A).</p>
    </section>
  )
}
