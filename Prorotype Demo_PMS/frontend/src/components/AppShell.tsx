import { Suspense } from 'react'
import { CalendarDays, FlaskConical, LogOut } from 'lucide-react'
import { Outlet, useNavigate } from 'react-router'
import { useAuth } from '@/data/auth'
import { useNavCollapsed } from '@/data/navPrefs'
import { ROLE_LABEL } from '@/lib/roles'
import { fmt, initials } from '@/lib/format'
import { MENU_ROUTES } from '@/lib/menu'
import { useMedia } from '@/lib/useMedia'
import Bellbox from '@/components/Bellbox'
import NavMenu, { type NavItem } from '@/components/NavMenu'
import { Skeleton } from '@/components/ui/skeleton'
import { Avatar, AvatarFallback } from '@/components/ui/avatar'
import { Button } from '@/components/ui/button'

/** App frame (CR-008, docs/design/06_UI_Standard.md section 5): fixed left menu and top bar; only the content scrolls.
 *  The menu is 264 px, or 72 px when collapsed (round 6); collapsing exists only from 768 px up. */
export default function Shell() {
  const { me, signOut } = useAuth()
  const nav = useNavigate()
  const [collapsedPref, setCollapsed] = useNavCollapsed()
  const wide = useMedia('(min-width: 768px)')
  const collapsed = wide && collapsedPref
  if (!me) return null
  const groups = new Map<string, NavItem[]>()
  for (const m of me.menu) {
    const r = MENU_ROUTES[m.id]
    if (!r) continue
    groups.set(r.group, [...(groups.get(r.group) ?? []), { id: m.id, path: r.path, label: r.label }])
  }
  return (
    <div className={`min-h-screen md:grid md:transition-[grid-template-columns] md:duration-200 ${collapsed ? 'md:grid-cols-[72px_minmax(0,1fr)]' : 'md:grid-cols-[264px_minmax(0,1fr)]'}`}>
      <NavMenu groups={groups} collapsed={collapsed} canCollapse={wide} onToggle={() => setCollapsed(!collapsedPref)} />
      <div className="flex min-w-0 flex-col">
        <header className="sticky top-0 z-30 flex min-h-14 flex-wrap items-center gap-3 border-b bg-card px-6 py-2">
          <span className="inline-flex h-7 items-center gap-1.5 rounded-full border bg-muted px-3 text-xs font-medium">
            <CalendarDays className="size-3.5 text-muted-foreground" />Ngày hệ thống {fmt(me.today)}
          </span>
          <div className="ml-auto flex items-center gap-2">
            {me.demo_mode && (
              <Button variant="outline" size="sm" onClick={() => nav('/demo')}><FlaskConical className="size-4" />Demo tools</Button>
            )}
            <Bellbox />
            <div className="ml-1 flex items-center gap-2.5 border-l pl-3">
              <Avatar><AvatarFallback className="bg-secondary text-xs font-semibold text-secondary-foreground">{initials(me.full_name)}</AvatarFallback></Avatar>
              <div className="hidden leading-tight md:block">
                <div className="text-sm font-medium">{me.full_name}</div>
                <div className="text-xs text-muted-foreground">{me.roles.map((r) => ROLE_LABEL[r] ?? r).join(' · ')} · {me.org_code}</div>
              </div>
            </div>
            <Button variant="ghost" size="icon" aria-label="Đăng xuất" title="Đăng xuất" onClick={signOut}><LogOut className="size-4" /></Button>
          </div>
        </header>
        <main className="min-w-0 flex-1 px-6 py-6 xl:px-8">
          {/* a screen opened for the first time loads its own file (CR-028 mục 6); the frame stays while it comes */}
          <Suspense fallback={<Skeleton aria-label="Đang tải màn hình" className="h-96 w-full" />}><Outlet /></Suspense>
        </main>
      </div>
    </div>
  )
}
