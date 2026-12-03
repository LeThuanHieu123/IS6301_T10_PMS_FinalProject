import { StrictMode, type ReactNode } from 'react'
import { createRoot } from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Navigate, Route, BrowserRouter, Routes } from 'react-router'
import { Toaster } from '@/components/ui/sonner'
import { AuthProvider, useAuth } from '@/data/auth'
import { MENU_ROUTES } from '@/lib/menu'
import Shell from '@/components/AppShell'
import Login from '@/pages/Login'
import Placeholder from '@/pages/Placeholder'
import Dashboard from '@/pages/Dashboard'
import DashboardReport from '@/pages/DashboardReport'
import DemoTools from '@/pages/DemoTools'
import Layouts from '@/pages/PageLayouts'
import NoRole from '@/pages/NoRole'
import OrgStructure from '@/pages/OrgStructure'
import EmployeeDirectory from '@/pages/EmployeeDirectory'
import AccessManagement from '@/pages/AccessManagement'
import DemoHrms from '@/pages/DemoHrms'
import DesignSystem from '@/pages/DesignSystem'
import PolicyList from '@/pages/PolicyList'
import PolicyDetail from '@/pages/PolicyDetail'
import CycleList from '@/pages/CycleList'
import CycleDetail from '@/pages/CycleDetail'
import NotificationSettings from '@/pages/NotificationSettings'
import KpiLibrary from '@/pages/KpiLibrary'
import KpiDetail from '@/pages/KpiDetail'
import KraDetail from '@/pages/KraDetail'
import TemplateList from '@/pages/TemplateList'
import TemplateDetail from '@/pages/TemplateDetail'
import RequestDetail from '@/pages/RequestDetail'
import GoalSheetList from '@/pages/GoalSheetList'
import GoalSheetDetail from '@/pages/GoalSheetDetail'
import MyReview from '@/pages/MyReview'
import Normalization from '@/pages/Normalization'
import TeamReview from '@/pages/TeamReview'
import TeamReviewDetail from '@/pages/TeamReviewDetail'
import DemoAchievements from '@/pages/DemoAchievements'
import { startPresence } from '@/data/presence'
import './index.css'

// Menus already built; every other menu shows the placeholder of its increment.
const SCREENS: Record<string, ReactNode> = {
  'MN-1.1': <Dashboard />,
  'MN-7.1': <OrgStructure />, 'MN-7.2': <EmployeeDirectory />, 'MN-8.3': <AccessManagement />,
  'MN-8.1': <PolicyList />, 'MN-8.2': <CycleList />, 'MN-8.4': <NotificationSettings />,
  'MN-2.1': <KpiLibrary />, 'MN-2.2': <TemplateList />, 'MN-3': <GoalSheetList />,
  'MN-4': <Normalization />, 'MN-5': <TeamReview />, 'MN-6': <MyReview />,
}
// Pages under a menu (detail, create): only routed when the user has that menu.
const SUB_SCREENS: Record<string, [string, ReactNode][]> = {
  'MN-1.1': [['/dashboard/reports/:reportId', <DashboardReport />]],
  'MN-8.1': [['/config/policy/:code', <PolicyDetail />]],
  'MN-8.2': [['/config/cycle/:id', <CycleDetail />]],
  'MN-2.1': [['/library/kpi/:code', <KpiDetail />], ['/library/kra/:code', <KraDetail />]],
  'MN-2.2': [['/library/templates/:code', <TemplateDetail />], ['/library/requests/:code', <RequestDetail />]],
  'MN-3': [['/goal-setting/:id', <GoalSheetDetail />]],
  'MN-5': [['/team-review/:id', <TeamReviewDetail />]],
}

const queryClient = new QueryClient({ defaultOptions: { queries: { refetchOnWindowFocus: false } } })

function App() {
  const { me, loading, offline, loadError } = useAuth()
  if (loading) return <div className="p-8 text-muted-foreground">Đang tải…</div>
  if (offline) return <div className="p-8 text-destructive">{loadError}</div>
  if (!me) return <Login />
  const first = me.menu[0] ? MENU_ROUTES[me.menu[0].id]?.path ?? '/dashboard' : '/dashboard'
  return (
    <Routes>
      <Route element={<Shell />}>
        {me.menu.map((m) => MENU_ROUTES[m.id] && <Route key={m.id} path={MENU_ROUTES[m.id].path} element={m.id === 'MN-1.1' && !me.roles.length ? <Placeholder /> : (SCREENS[m.id] ?? <Placeholder />)} />)}
        {me.menu.flatMap((m) => (SUB_SCREENS[m.id] ?? []).map(([path, el]) => <Route key={path} path={path} element={el} />))}
        {me.demo_mode && <Route path="/demo" element={<DemoTools />} />}
        {me.demo_mode && <Route path="/demo/layouts" element={<Layouts />} />}
        {me.demo_mode && <Route path="/demo/design-system" element={<DesignSystem />} />}
        {me.demo_mode && <Route path="/demo/hrms" element={<DemoHrms />} />}
        {me.demo_mode && <Route path="/demo/achievements" element={<DemoAchievements />} />}
        <Route path="*" element={me.menu.length ? <Navigate to={first} replace /> : <NoRole />} />
      </Route>
    </Routes>
  )
}

startPresence()

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BrowserRouter>
          <App />
        </BrowserRouter>
        <Toaster richColors position="top-right" />
      </AuthProvider>
    </QueryClientProvider>
  </StrictMode>,
)
