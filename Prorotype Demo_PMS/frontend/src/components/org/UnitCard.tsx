import { Building2, FolderTree, Minus, Network, Plus } from 'lucide-react'
import type { Unit } from '@/data/org'

type Dept = Unit['departments'][number]

/** Compact node of the organisation view (CR-002): a unit (group, HQ, campus) or one of its departments.
 *  Counts are people who are Active (PM-01, no names). The open buttons exist only when the backend allows them
 *  (allowed_actions 'show_details', PM-02 scope; DR-01 "Show details" on a department). */
export function UnitCard({ u, kids, collapsed, onToggle, onOpen }: { u: Unit; kids: number; collapsed: boolean; onToggle: () => void; onOpen: () => void }) {
  const people = u.departments.length ? u.active_count : u.subtree_active_count
  return (
    <div className="w-64 rounded-xl border bg-card p-3 shadow-xs">
      <div className="flex items-start gap-2">
        <Building2 className="mt-0.5 size-4 shrink-0 text-brand" />
        <div className="min-w-0 flex-1">
          <div className="line-clamp-2 text-sm font-semibold leading-snug text-brand" title={u.org_name}>{u.org_name}</div>
          <div className="text-xs text-muted-foreground">{u.org_code} · {u.org_type}{u.city ? ` · ${u.city}` : ''}</div>
          <div className="text-xs text-muted-foreground">{u.departments.length ? `${u.departments.length} department · ` : ''}{people} nhân viên</div>
        </div>
        {kids > 0 && (
          <button type="button" onClick={onToggle} aria-label={collapsed ? `Mở ${u.org_name}` : `Thu ${u.org_name}`}
            className="grid size-6 shrink-0 place-items-center rounded-full border border-input bg-card text-muted-foreground transition-colors hover:border-primary hover:text-primary">
            {collapsed ? <Plus className="size-3" /> : <Minus className="size-3" />}
          </button>
        )}
      </div>
      {u.allowed_actions.includes('show_details') && (
        <button type="button" onClick={onOpen} className="mt-1 inline-flex min-h-6 items-center gap-1 text-xs font-medium text-primary hover:underline">
          <Network className="size-3.5" />Org chart cả đơn vị
        </button>
      )}
    </div>
  )
}

export function DeptCard({ d, onOpen }: { d: Dept; onOpen: () => void }) {
  return (
    <div className="w-64 rounded-xl border bg-card px-3 py-2.5 shadow-xs">
      <div className="flex items-start gap-2">
        <FolderTree className="mt-0.5 size-4 shrink-0 text-muted-foreground" />
        <div className="line-clamp-2 min-w-0 flex-1 text-sm leading-snug" title={d.dept_name}>{d.dept_name}</div>
      </div>
      <div className="mt-1 flex items-center justify-between pl-6 text-xs text-muted-foreground">
        <span>{d.active_count} nhân viên</span>
        {d.allowed_actions.includes('show_details') && (
          <button type="button" onClick={onOpen} className="inline-flex min-h-6 items-center text-xs font-medium text-primary hover:underline">Show details</button>
        )}
      </div>
    </div>
  )
}
