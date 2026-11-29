import type { ReactNode } from 'react'

type Props = { tabs?: ReactNode; toolbar?: ReactNode; children: ReactNode }

/** The white panel of every list (CR-013, standard section 6): status tabs, then the toolbar (FilterBar), then the
 *  table with its page foot, all in one card. Inner tables of a detail tab use it without tabs and toolbar. Clips with
 *  overflow-clip, not hidden: the sideways scrollbar of a wide table can then stick to the screen (decision 0024 B5). */
export default function ListPanel({ tabs, toolbar, children }: Props) {
  return (
    <section className="overflow-clip rounded-xl border bg-card shadow-xs">
      {tabs}
      {toolbar && <div className="border-b px-4 py-3">{toolbar}</div>}
      {children}
    </section>
  )
}

/** Inside the panel: loading rows, an error line, or the empty block, in the panel's own padding. */
export function PanelNote({ children }: { children: ReactNode }) {
  return <div className="px-4 py-6">{children}</div>
}
