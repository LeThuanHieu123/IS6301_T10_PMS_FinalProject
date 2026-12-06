import { lazy, StrictMode, type ReactNode } from 'react'
import { createRoot } from 'react-dom/client'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { Navigate, Route, BrowserRouter, Routes } from 'react-router'
import { Toaster } from '@/components/ui/sonner'
import { AuthProvider, useAuth } from '@/data/auth'
import { MENU_ROUTES } from '@/lib/menu'
import Shell from '@/components/AppShell'
import Login from '@/pages/Login'
import { startPresence } from '@/data/presence'
import './index.css'

// Every screen is its own file in the build, loaded the first time it is opened (CR-028 mục 6: the first page no longer
// downloads all 25 screens; AppShell shows a light placeholder while one loads).
const Placeholder = lazy(() => import('@/pages/Placeholder'))
const Dashboard = lazy(() => import('@/pages/Dashboard'))
const DashboardReport = lazy(() => import('@/pages/DashboardReport'))
const DemoTools = lazy(() => import('@/pages/DemoTools'))
const Layouts = lazy(() => import('@/pages/PageLayouts'))
const NoRole = lazy(() => import('@/pages/NoRole'))
const OrgStructure = lazy(() => import('@/pages/OrgStructure'))
const EmployeeDirectory = lazy(() => import('@/pages/EmployeeDirectory'))
const AccessManagement = lazy(() => import('@/pages/AccessManagement'))
const DemoHrms = lazy(() => import('@/pages/DemoHrms'))
const DesignSystem = lazy(() => import('@/pages/DesignSystem'))
const PolicyList = lazy(() => import('@/pages/PolicyList'))
const PolicyDetail = lazy(() => import('@/pages/PolicyDetail'))
const CycleList = lazy(() => import('@/pages/CycleList'))
const CycleDetail = lazy(() => import('@/pages/CycleDetail'))
const NotificationSettings = lazy(() => import('@/pages/NotificationSettings'))
const KpiLibrary = lazy(() => import('@/pages/KpiLibrary'))
const KpiDetail = lazy(() => import('@/pages/KpiDetail'))
const KraDetail = lazy(() => import('@/pages/KraDetail'))
const TemplateList = lazy(() => import('@/pages/TemplateList'))
const TemplateDetail = lazy(() => import('@/pages/TemplateDetail'))
const RequestDetail = lazy(() => import('@/pages/RequestDetail'))
const GoalSheetList = lazy(() => import('@/pages/GoalSheetList'))
const GoalSheetDetail = lazy(() => import('@/pages/GoalSheetDetail'))
const MyReview = lazy(() => import('@/pages/MyReview'))
const Normalization = lazy(() => import('@/pages/Normalization'))
const TeamReview = lazy(() => import('@/pages/TeamReview'))
const TeamReviewDetail = lazy(() => import('@/pages/TeamReviewDetail'))
const DemoAchievements = lazy(() => import('@/pages/DemoAchievements'))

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
