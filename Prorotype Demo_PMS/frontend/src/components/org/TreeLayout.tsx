import type { ReactNode } from 'react'
import type { Layout } from '@/lib/orgLayout'

export type TreeItem<T> = { key: string; data: T; children: TreeItem<T>[] }

type Props<T> = {
  node: TreeItem<T>
  layout: Layout
  collapsed: Set<string>
  render: (node: TreeItem<T>, depth: number) => ReactNode
  depth?: number
}

const LINE = 'bg-muted-foreground/40'   // neutral connector lines (CR-008 round 5)
const GAP = 20 // px: length of each connector segment

/** Draws one tree with thin right-angle connectors (CR-002).
 *  horizontal: root on the left, children in a column to its right; vertical: root on top, children in a row below.
 *  Children of a key in `collapsed` are not drawn. */
export default function TreeLayout<T>({ node, layout, collapsed, render, depth = 0 }: Props<T>) {
  const kids = collapsed.has(node.key) ? [] : node.children
  const h = layout === 'horizontal'
  return (
    <div className={h ? 'flex flex-row items-center' : 'flex flex-col items-center'}>
      <div data-node={node.key} className="shrink-0">{render(node, depth)}</div>
      {kids.length > 0 && (
        <>
          <div className={`${LINE} shrink-0`} style={h ? { width: GAP, height: 1 } : { width: 1, height: GAP }} />
          <div className={h ? 'flex flex-col' : 'flex flex-row'}>
            {kids.map((c, i) => (
              <div key={c.key} className={`relative flex ${h ? 'flex-row items-center py-1.5' : 'flex-col items-center px-2'}`}>
                {kids.length > 1 && (
                  <span className={`absolute ${LINE}`} style={h
                    ? { left: 0, width: 1, top: i === 0 ? '50%' : 0, bottom: i === kids.length - 1 ? '50%' : 0 }
                    : { top: 0, height: 1, left: i === 0 ? '50%' : 0, right: i === kids.length - 1 ? '50%' : 0 }} />
                )}
                <div className={`${LINE} shrink-0`} style={h ? { width: GAP, height: 1 } : { width: 1, height: GAP }} />
                <TreeLayout node={c} layout={layout} collapsed={collapsed} render={render} depth={depth + 1} />
              </div>
            ))}
          </div>
        </>
      )}
    </div>
  )
}
