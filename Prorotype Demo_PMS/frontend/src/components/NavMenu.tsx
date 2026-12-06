import { useEffect, useRef, useState } from 'react'
import {
  ChevronDown, ClipboardCheck, LayoutDashboard, Library, type LucideIcon, Network, PanelLeftClose, PanelLeftOpen, Scale, Settings, Target, Users,
} from 'lucide-react'
import { NavLink, useLocation } from 'react-router'
import { useEnter } from '@/lib/motion'
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/popover'
import BrandMark from '@/components/BrandMark'

export type NavItem = { id: string; path: string; label: string }

type Props = { groups: Map<string, NavItem[]>; collapsed: boolean; canCollapse: boolean; onToggle: () => void }

/** Icon of each menu group (spec/menu_access.yaml groups 1 - 8). */
const GROUP_ICON: Record<string, LucideIcon> = {
  '1': LayoutDashboard, '2': Library, '3': Target, '4': Scale, '5': Users, '6': ClipboardCheck, '7': Network, '8': Settings,
}
// Solid Rose ring with a white gap, so it shows on the Rose row too (reviewer CR008_1 finding 2).
const FOCUS = 'outline-none focus-visible:ring-2 focus-visible:ring-sidebar-ring focus-visible:ring-offset-2'
const ROW = `flex min-h-10.5 w-full items-center gap-3 rounded-lg px-3 py-2 text-left text-nav leading-snug transition-colors ${FOCUS}`
const ICON_BTN = `mx-auto grid size-11 place-items-center rounded-lg transition-colors ${FOCUS}`
const PARENT_ON = 'bg-sidebar-primary font-semibold text-sidebar-primary-foreground'
const PARENT_OFF = 'font-medium text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground'
const iconOf = (g: string) => GROUP_ICON[g.split('.')[0]] ?? LayoutDashboard

/** Left menu (CR-008, standard section 5): parent = menu group numbered as in the docx, children = its screens.
 *  Expanded: a click on a parent opens its children (one group at a time, GSAP fade-in); a group with one screen is a
 *  direct link; the parent of the current screen is filled with Rose, the selected child gets a Rose bar.
 *  Collapsed (round 6): icons only; a group with several screens opens a small panel on the right.
 *  Which items show comes from the backend (/api/auth/me menu), never from here. */
export default function NavMenu({ groups, collapsed, canCollapse, onToggle }: Props) {
  const { pathname } = useLocation()
  const isOn = (path: string) => pathname === path || pathname.startsWith(`${path}/`)
  const current = [...groups.entries()].find(([, items]) => items.some((it) => isOn(it.path)))?.[0] ?? null
  const [open, setOpen] = useState<string | null>(current)
  const [fly, setFly] = useState<string | null>(null)
  useEffect(() => { if (current) setOpen(current) }, [current])
  const list = useRef<HTMLUListElement>(null)
  useEnter(list, [open, collapsed])
  const toggle = canCollapse && (
    <button type="button" onClick={onToggle} aria-label={collapsed ? 'Mở rộng menu' : 'Thu gọn menu'} title={collapsed ? 'Mở rộng menu' : 'Thu gọn menu'}
      className={`grid size-8 shrink-0 place-items-center rounded-md text-sidebar-muted transition-colors hover:bg-sidebar-accent hover:text-sidebar-accent-foreground ${FOCUS}`}>
      {collapsed ? <PanelLeftOpen className="size-4.5" /> : <PanelLeftClose className="size-4.5" />}
    </button>
  )

  return (
    <nav className="border-b border-sidebar-border bg-sidebar text-sidebar-foreground md:sticky md:top-0 md:h-screen md:overflow-y-auto md:border-r md:border-b-0">
      {collapsed ? (
        <div className="flex flex-col items-center gap-3 pt-5 pb-4">
          <span title="PMS · VietGrowth Group"><BrandMark className="size-10" /></span>
          {toggle}
        </div>
      ) : (
        <div className="flex items-center gap-2.5 px-5 pt-5 pb-5">
          <BrandMark className="size-10" />
          <div className="min-w-0 flex-1 leading-tight">
            <div className="text-sm font-semibold">PMS</div>
            <div className="text-xs text-sidebar-muted">VietGrowth Group</div>
          </div>
          {toggle}
        </div>
      )}
      <div className="space-y-1.5 px-3 pb-6">
        {[...groups.entries()].map(([g, items]) => {
          const Icon = iconOf(g)
          const tone = g === current ? PARENT_ON : PARENT_OFF
          if (collapsed) {
            if (items.length === 1) {
              return <NavLink key={g} to={items[0].path} aria-label={g} title={g} className={`${ICON_BTN} ${tone}`}><Icon className="size-4.5" /></NavLink>
            }
            return (
              <Popover key={g} open={fly === g} onOpenChange={(o) => setFly(o ? g : null)}>
                <PopoverTrigger asChild>
                  <button type="button" aria-label={g} title={g} aria-current={g === current ? 'true' : undefined} className={`${ICON_BTN} ${tone}`}><Icon className="size-4.5" /></button>
                </PopoverTrigger>
                <PopoverContent side="right" align="start" sideOffset={18} className="w-64 p-2">
                  <div className="px-2 pt-1 pb-1.5 text-xs font-semibold text-muted-foreground">{g}</div>
                  {items.map((it) => (
                    <NavLink key={it.id} to={it.path} onClick={() => setFly(null)}
                      className={({ isActive }) => `flex min-h-9.5 items-center rounded-md px-2 text-nav transition-colors ${FOCUS} ${isActive
                        ? 'bg-primary/10 font-semibold text-primary' : 'hover:bg-accent'}`}>
                      {it.label}
                    </NavLink>
                  ))}
                </PopoverContent>
              </Popover>
            )
          }
          if (items.length === 1) {
            return (
              <NavLink key={g} to={items[0].path} title={items[0].label} className={`${ROW} ${tone}`}>
                <Icon className="size-4.5 shrink-0" />{g}
              </NavLink>
            )
          }
          const expanded = open === g
          const listId = `nav-group-${g.split('.')[0]}`
          return (
            <div key={g}>
              <button type="button" aria-expanded={expanded} aria-controls={listId} onClick={() => setOpen(expanded ? null : g)} className={`${ROW} ${tone}`}>
                <Icon className="size-4.5 shrink-0" />
                <span className="flex-1">{g}</span>
                <ChevronDown className={`size-4 shrink-0 transition-transform duration-150 ${expanded ? 'rotate-180' : ''}`} />
              </button>
              {expanded && (
                <ul ref={list} id={listId} className="my-1.5 ml-[1.3rem] space-y-0.5 border-l border-sidebar-border">
                  {items.map((it) => (
                    <li key={it.id}>
                      <NavLink to={it.path}
                        className={({ isActive }) => `-ml-px flex min-h-9.5 items-center rounded-r-md border-l-2 pr-2 pl-4 text-nav transition-colors ${FOCUS} ${isActive
                          ? 'border-sidebar-ring font-semibold text-sidebar-primary'
                          : 'border-transparent text-sidebar-muted hover:bg-sidebar-accent hover:text-sidebar-accent-foreground'}`}>
                        {it.label}
                      </NavLink>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          )
        })}
      </div>
    </nav>
  )
}
