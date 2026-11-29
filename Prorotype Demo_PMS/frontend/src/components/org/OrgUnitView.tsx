import { useMemo, useState } from 'react'
import type { Unit } from '@/data/org'
import type { Layout } from '@/lib/orgLayout'
import TreeLayout, { type TreeItem } from '@/components/org/TreeLayout'
import Viewport from '@/components/org/Viewport'
import { DeptCard, UnitCard } from '@/components/org/UnitCard'

type Dept = Unit['departments'][number]
type Item = { unit: Unit; dept?: Dept }
type Open = (org: string, dept: string | null) => void

/** "Theo tổ chức" (CR-002): group → HQ → campus → department, counts only (PM-01).
 *  Campuses start folded; (+) / (−) open and fold a branch. `dept` filter keeps one department under every unit and
 *  starts with the campuses that have it open (the page remounts this view when the filter changes). */
export default function OrgUnitView({ units, layout, dept, onOpen }: { units: Unit[]; layout: Layout; dept: string | null; onOpen: Open }) {
  const roots = useMemo(() => buildTree(units, dept), [units, dept])
  const [collapsed, setCollapsed] = useState<Set<string>>(() => new Set(units
    .filter((u) => u.org_type === 'Campus' && !(dept && u.departments.some((d) => d.dept_code === dept)))
    .map((u) => u.org_code)))
  const toggle = (k: string) => setCollapsed((s) => { const n = new Set(s); if (n.has(k)) n.delete(k); else n.add(k); return n })
  const render = (n: TreeItem<Item>) => n.data.dept
    ? <DeptCard d={n.data.dept} onOpen={() => onOpen(n.data.unit.org_code, n.data.dept!.dept_code)} />
    : <UnitCard u={n.data.unit} kids={n.children.length} collapsed={collapsed.has(n.key)} onToggle={() => toggle(n.key)} onOpen={() => onOpen(n.data.unit.org_code, null)} />
  if (!roots.length) return <p className="text-sm text-muted-foreground">Không có đơn vị nào.</p>
  return (
    <Viewport fitKey={`org|${layout}|${dept}`} grow={layout === 'horizontal' ? 'x' : 'y'}>
      <div className={layout === 'horizontal' ? 'flex flex-col gap-6' : 'flex flex-row items-start gap-10'}>
        {roots.map((r) => <TreeLayout key={r.key} node={r} layout={layout} collapsed={collapsed} render={render} />)}
      </div>
    </Viewport>
  )
}

function buildTree(units: Unit[], dept: string | null): TreeItem<Item>[] {
  const byParent = new Map<string | null, Unit[]>()
  for (const u of units) byParent.set(u.parent_org_code ?? null, [...(byParent.get(u.parent_org_code ?? null) ?? []), u])
  const make = (u: Unit): TreeItem<Item> => ({
    key: u.org_code,
    data: { unit: u },
    children: [
      ...u.departments.filter((d) => !dept || d.dept_code === dept).map((d) => ({ key: `${u.org_code}/${d.dept_code}`, data: { unit: u, dept: d }, children: [] })),
      ...(byParent.get(u.org_code) ?? []).map(make),
    ],
  })
  return (byParent.get(null) ?? []).map(make)
}
