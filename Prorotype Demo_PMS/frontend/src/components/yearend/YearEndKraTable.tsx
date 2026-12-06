import type { MidYear, Side } from '@/data/midyear'
import type { KraLevels } from '@/data/levelResult'
import { scoreOf, type YearEndScore } from '@/data/yearend'
import { hiddenShort } from '@/lib/review'
import DataTable, { type Column } from '@/components/ds/DataTable'
import ListPanel from '@/components/ds/ListPanel'
import LevelChip from '@/components/midyear/LevelChip'
import { WeightPill } from '@/components/template/TemplateKpiCards'

type KraScore = YearEndScore['kras'][number]
type Row = KraLevels & { s: KraScore | null }

/** Four digits, as the backend keeps six (ADR-09): 7.758 → "7.7580". */
const n4 = (v: number) => v.toFixed(4)

/** One cell: the score (only the L1 and HR get it, VIS-4) and the level chip, or the words of a side not shown yet. */
function Cell({ score, level, hidden }: { score: number | undefined; level: string | null; hidden: string | null }) {
  if (hidden) return <span className="text-sm text-muted-foreground">{hidden}</span>
  return (
    <span className="inline-flex items-center gap-2">
      {score !== undefined && <span className="tabular-nums">{n4(score)}</span>}
      <LevelChip code={level} />
    </span>
  )
}

/** "Kết quả Year-End" by KRA (CR-031, decision 0034 B4.1): one table instead of the level table and the score table of
 *  CR-030. # · KRA (name, code) · Trọng số · Tự đánh giá · L1 đánh giá · Kết quả; a cell is the score with 4 digits and its
 *  level when the reader may see the score (score part of the block), else the level only; a side not shown yet reads
 *  like the KPI table (hiddenShort). Every number and level comes from the backend (services/rating/score.py). */
export default function YearEndKraTable({ b }: { b: MidYear }) {
  const score = scoreOf(b)
  const rows: Row[] = b.result.kras.map((k) => ({ ...k, s: score?.kras.find((x) => x.kra_code === k.kra_code) ?? null }))
  const hide = (side: Side) => (!(side === 'Employee' ? b.self_side : b.l1_side).visible ? hiddenShort(b, side) : null)
  const both = hide('L1') ?? hide('Employee')
  const columns: Column<Row>[] = [
    { key: 'kra', header: 'KRA', wrap: true, cell: (k) => (
      <><span className="font-medium">{k.kra_name}</span><div className="mt-0.5 font-mono text-xs text-muted-foreground">{k.kra_code}</div></>
    ) },
    { key: 'weight', header: 'Trọng số', width: '7rem', align: 'center', cell: (k) => <WeightPill value={k.kra_weight} /> },
    { key: 'self', header: 'Tự đánh giá', width: '10rem', align: 'center', cell: (k) => <Cell score={k.s?.self} level={k.self} hidden={hide('Employee')} /> },
    { key: 'l1', header: 'L1 đánh giá', width: '10rem', align: 'center', cell: (k) => <Cell score={k.s?.l1} level={k.l1} hidden={hide('L1')} /> },
    { key: 'level', header: 'Kết quả', width: '10rem', align: 'center', cell: (k) => <Cell score={k.s?.score} level={k.level} hidden={both} /> },
  ]
  return (
    <ListPanel>
      <DataTable<Row> label="Kết quả Year-End theo KRA" rows={rows} columns={columns} rowKey={(k) => k.kra_code} paged={false} lock={1} />
    </ListPanel>
  )
}
