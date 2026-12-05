import type { MyKra } from '@/data/midyear'
import ClampText from '@/components/ClampText'
import CollapseFrame from '@/components/ds/CollapseFrame'
import Labeled from '@/components/ds/Labeled'
import RichText from '@/components/ds/RichText'
import { WeightPill } from '@/components/template/TemplateKpiCards'

type Props = { kra: MyKra; open: boolean; onToggle: () => void }

/** The frame "KRA" of the KPI drawer (CR-026 mục F, sample UI 3), closed at first: closed it holds the word KRA and the name of
 *  the KRA in grey; open, one group per line: the name; the code and "Trọng số KRA" as a pill; the description (from the library,
 *  cut after 3 lines like the KPI one; none when empty); the number of KPI. */
export default function KraFrame({ kra, open, onToggle }: Props) {
  return (
    <CollapseFrame title="KRA" hint={kra.kra_name} open={open} onToggle={onToggle}>
      <p className="text-[17px] leading-snug font-semibold">{kra.kra_name}</p>
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
        <span className="font-mono text-sm">{kra.kra_code}</span>
        <span aria-hidden className="h-5 w-px bg-border" />
        <span className="text-sm text-muted-foreground">Trọng số KRA</span>
        <WeightPill value={kra.kra_weight} />
      </div>
      <Labeled label="Mô tả KRA">
        {kra.kra_description
          ? <ClampText resetKey={kra.kra_code} className="text-sm"><RichText value={kra.kra_description} /></ClampText>
          : <span className="text-muted-foreground">—</span>}
      </Labeled>
      <p className="text-sm"><span className="text-muted-foreground">Số KPI:</span> <span className="font-medium tabular-nums">{kra.kpis.length}</span></p>
    </CollapseFrame>
  )
}
