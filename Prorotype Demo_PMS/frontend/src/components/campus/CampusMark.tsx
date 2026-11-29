import { RefreshCw } from 'lucide-react'

type Props = { own?: boolean; changed?: boolean; org?: string | null; ownLabel?: string }

/** Marks of the bản campus on a KRA, a KPI or a rubric (INC-4): chip "Riêng C02" for the campus part in force
 *  (BR-40.1), icon for an item the new bản gốc version changed (BR-40.3). Nothing for Corporate HR (org empty). */
export default function CampusMark({ own, changed, org, ownLabel }: Props) {
  if (!org || (!own && !changed)) return null
  return (
    <span className="inline-flex shrink-0 items-center gap-1.5">
      {own && <span className="inline-flex h-6 items-center rounded-full bg-primary/10 px-2 text-xs font-medium whitespace-nowrap text-primary">{ownLabel ?? `Riêng ${org}`}</span>}
      {changed && (
        <span title="Bản gốc version mới đổi mục này" className="inline-flex size-6 items-center justify-center rounded-full bg-accent text-accent-foreground">
          <RefreshCw className="size-3.5" aria-hidden /><span className="sr-only">Bản gốc version mới đổi mục này</span>
        </span>
      )}
    </span>
  )
}
