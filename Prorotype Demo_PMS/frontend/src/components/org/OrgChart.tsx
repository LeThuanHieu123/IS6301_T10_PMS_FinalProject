import { useMemo, useState } from 'react'
import type { Chart, ChartNode } from '@/data/org'
import type { Layout } from '@/lib/orgLayout'
import PersonCard from '@/components/org/PersonCard'
import TreeLayout, { type TreeItem } from '@/components/org/TreeLayout'
import Viewport from '@/components/org/Viewport'

type Props = {
  chart: Chart
  layout: Layout
  selected: string | null
  focus: string | null
  dimmed: (n: ChartNode) => boolean
  onPick: (n: ChartNode) => void
}

/** "Theo quan hệ báo cáo" (CR-002): organisation chart by Reports To. People who left are never in the data (BR-30.1);
 *  a vacant L1 position comes as a 'vacancy' node with the direct reports below it. A root whose L1 is outside the
 *  chart shows its upline label ("Báo cáo cho: …", from the backend) above its card. */
export default function OrgChart({ chart, layout, selected, focus, dimmed, onPick }: Props) {
  const roots = useMemo(() => chart.roots.map(toItem), [chart])
  const [collapsed, setCollapsed] = useState<Set<string>>(new Set())
  const toggle = (k: string) => setCollapsed((s) => { const n = new Set(s); if (n.has(k)) n.delete(k); else n.add(k); return n })
  if (!roots.length) return <p className="text-sm text-muted-foreground">Không có nhân viên nào đang làm việc ở đây.</p>
  const render = (n: TreeItem<ChartNode>, depth: number) => (
    <div className="pb-2">
      {depth === 0 && n.data.upline && <div className="mb-1 max-w-64 truncate text-xs text-muted-foreground" title={n.data.upline}>↑ {n.data.upline}</div>}
      <PersonCard node={n.data} showDept={!chart.dept_code} selected={selected === n.key} dimmed={dimmed(n.data)}
        collapsed={collapsed.has(n.key)} onPick={() => onPick(n.data)} onToggle={() => toggle(n.key)} />
    </div>
  )
  const size = countNodes(roots)
  return (
    <Viewport fitKey={`chart|${chart.org_code}|${chart.dept_code}|${layout}|${size}`} grow={layout === 'horizontal' ? 'x' : 'y'} focus={focus}>
      <div className={layout === 'horizontal' ? 'flex flex-col gap-6' : 'flex flex-row items-start gap-10'}>
        {roots.map((r) => <TreeLayout key={r.key} node={r} layout={layout} collapsed={collapsed} render={render} />)}
      </div>
    </Viewport>
  )
}

const toItem = (n: ChartNode): TreeItem<ChartNode> => ({ key: n.key, data: n, children: n.children.map(toItem) })

const countNodes = (items: TreeItem<ChartNode>[]): number => items.reduce((s, i) => s + 1 + countNodes(i.children), 0)
