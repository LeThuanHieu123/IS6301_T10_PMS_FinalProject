import { PenLine, Sigma, Zap } from 'lucide-react'
import type { MyKpi } from '@/data/midyear'

// Indigo of the palette = the colour of KPI data (06_UI_Standard mục 2); text ≈ 8,4 : 1 on its tint. Not grey any more: the BA lead
// asked for tags that stand out (decision 0031 E5). Not Rose (things to press), not a status colour (the KPI kind is no status).
const TAG = 'inline-flex h-7 shrink-0 items-center gap-1.5 rounded-full border border-tertiary/30 bg-tertiary/10 px-3 text-xs font-semibold whitespace-nowrap text-tertiary'

function Tag({ icon: Icon, text }: { icon: typeof Sigma; text: string }) {
  return <span data-testid="kpi-tag" className={TAG}><Icon aria-hidden className="size-3.5" strokeWidth={2.25} />{text}</span>
}

/** The kind of a KPI as tags on the head line of the frame KPI, next to the open / close mark (decision 0031 E5):
 *  "Cộng dồn trong năm" when it adds up over the year, then "Automation" or "Manual" (how its achievement comes in).
 *  Both flags come from the goal sheet the backend sends. */
export default function KpiTypeTags({ k }: { k: MyKpi }) {
  return (
    <span className="flex flex-wrap items-center justify-end gap-2">
      {k.cumulative === 'Y' && <Tag icon={Sigma} text="Cộng dồn trong năm" />}
      {k.auto_rating === 'Y' ? <Tag icon={Zap} text="Automation" /> : <Tag icon={PenLine} text="Manual" />}
    </span>
  )
}
