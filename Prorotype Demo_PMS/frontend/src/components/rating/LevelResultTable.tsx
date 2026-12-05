import type { KraLevels, LevelResult } from '@/data/levelResult'
import DataTable, { type Column } from '@/components/ds/DataTable'
import ListPanel from '@/components/ds/ListPanel'
import LevelChip from '@/components/midyear/LevelChip'
import { WeightPill } from '@/components/template/TemplateKpiCards'

const COLUMNS: Column<KraLevels>[] = [
  { key: 'kra', header: 'KRA', wrap: true, cell: (k) => (
    <><span className="font-medium">{k.kra_name}</span><div className="mt-0.5 font-mono text-xs text-muted-foreground">{k.kra_code}</div></>
  ) },
  { key: 'weight', header: 'Trọng số', width: '8rem', align: 'center', cell: (k) => <WeightPill value={k.kra_weight} /> },
  { key: 'self', header: 'Tự đánh giá', width: '8rem', align: 'center', cell: (k) => <LevelChip code={k.self} /> },
  { key: 'l1', header: 'L1 đánh giá', width: '8rem', align: 'center', cell: (k) => <LevelChip code={k.l1} /> },
  { key: 'level', header: 'Kết quả', width: '8rem', align: 'center', cell: (k) => <LevelChip code={k.level} /> },
]

/** One row per KRA: weight, then one level chip per column: Tự đánh giá, L1 đánh giá, Kết quả (decision 0032, CR-029), in
 *  the list table of the tab KPI (`#` and the KRA stay in view when a phone scrolls the frame). Every level comes from the
 *  backend (services/rating/score.py); a level the viewer may not see yet, or not complete yet, is "—". Shared by the
 *  Mid-Year result now and the Year-End final rating later (decision 0032 B3). */
export default function LevelResultTable({ r, caption }: { r: LevelResult; caption: string }) {
  return (
    <ListPanel>
      <DataTable<KraLevels> label={caption} rows={r.kras} columns={COLUMNS} rowKey={(k) => k.kra_code} paged={false} lock={1} />
    </ListPanel>
  )
}
