import type { MidYear, MyKpi, Side } from '@/data/midyear'
import { phaseOf } from '@/data/yearend'
import { sideLevel } from '@/lib/review'
import { pct } from '@/lib/weights'
import ListPanel from '@/components/ds/ListPanel'
import LevelChip from '@/components/midyear/LevelChip'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

/** The chips of one side of a KRA in KPI order; hover shows the KPI code and name. A side not shown yet is "—". */
function Levels({ kpis, side, hidden }: { kpis: MyKpi[]; side: Side; hidden: boolean }) {
  if (hidden) return <span className="text-muted-foreground">—</span>
  return (
    <span className="inline-flex flex-wrap gap-1.5">
      {kpis.map((k) => <LevelChip key={k.kpi_code} code={sideLevel(k, side)} title={`${k.kpi_code} · ${k.kpi_name}`} />)}
    </span>
  )
}

/** "Kết quả Mid-Year" (BR-47.4, decision 0027 B7): one row per KRA with its weight and the level of every KPI of each side.
 *  Who sees a side's levels follows BR-36.7. No score: Mid-Year gives none (BR-33.2); the total is counted at Year-End. */
export default function ResultsTable({ b }: { b: MidYear }) {
  const round = phaseOf(b) === 'YE' ? 'Year-End' : 'Mid-Year'
  return (
    <section aria-label={`Kết quả ${round}`} className="space-y-2">
      <h3 className="text-base font-semibold">Kết quả {round}</h3>
      <ListPanel>
        <Table aria-label={`Kết quả ${round} theo KRA`} bare>
          <TableHeader>
            <TableRow><TableHead>KRA</TableHead><TableHead className="w-28 text-center">Trọng số</TableHead>
              <TableHead>Tự đánh giá</TableHead><TableHead>L1 đánh giá</TableHead></TableRow>
          </TableHeader>
          <TableBody>
            {b.kras.map((k) => (
              <TableRow key={k.kra_code}>
                <TableCell className="whitespace-normal"><span className="font-medium">{k.kra_name}</span><div className="font-mono text-xs text-muted-foreground">{k.kra_code}</div></TableCell>
                <TableCell className="text-center tabular-nums">{pct(k.kra_weight)}</TableCell>
                <TableCell className="whitespace-normal"><Levels kpis={k.kpis} side="Employee" hidden={!b.self_side.visible} /></TableCell>
                <TableCell className="whitespace-normal"><Levels kpis={k.kpis} side="L1" hidden={!b.l1_side.visible} /></TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </ListPanel>
      <p className="text-sm text-muted-foreground">{round === 'Year-End'
        ? 'Điểm Year-End tính từ mức tự đánh giá và mức L1 chọn sau khi L1 Submit; nhân viên xem mức L1 và điểm sau khi công bố.'
        : 'Điểm tổng tính ở Year-End. Mid-Year chỉ để định hướng, không tính điểm.'}</p>
    </section>
  )
}
