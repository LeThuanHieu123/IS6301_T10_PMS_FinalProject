// Route and increment of each menu id (spec/menu_access.yaml ids; plan section 7 for the increment).
// Which menus a user sees comes from the backend (/api/auth/me), never from here.
export type MenuRoute = { path: string; label: string; group: string; inc: string }

export const MENU_ROUTES: Record<string, MenuRoute> = {
  'MN-1.1': { path: '/dashboard', label: 'Overview', group: '1. Dashboard', inc: 'INC-9' },
  // CR-003: no menu 1.2; report pages D1 - D10 open from cards, charts and the "Tất cả báo cáo" list inside Overview (INC-9).
  'MN-2.1': { path: '/library/kpi', label: 'KRA - KPI Library', group: '2. Appraisal Parameter Library', inc: 'INC-3' },
  'MN-2.2': { path: '/library/templates', label: 'Designation Based Template Library', group: '2. Appraisal Parameter Library', inc: 'INC-3, INC-4' },
  'MN-3': { path: '/goal-setting', label: 'Employee Goal Setting', group: '3. Employee Goal Setting', inc: 'INC-5' },
  'MN-4': { path: '/normalization', label: 'Normalization', group: '4. Normalization', inc: 'INC-8' },
  'MN-5': { path: '/team-review', label: 'Team Appraisal Review', group: '5. Team Appraisal Review', inc: 'INC-6, INC-7' },
  'MN-6': { path: '/my-review', label: 'My Appraisal Rating & Review', group: '6. My Appraisal Rating & Review', inc: 'INC-6, INC-7' },
  'MN-7.1': { path: '/org/structure', label: 'Org Structure', group: '7. Organization', inc: 'INC-1' },
  'MN-7.2': { path: '/org/directory', label: 'Employee Directory', group: '7. Organization', inc: 'INC-1' },
  'MN-8.1': { path: '/config/policy', label: 'Appraisal Policy', group: '8. Configuration', inc: 'INC-2' },
  'MN-8.2': { path: '/config/cycle', label: 'Appraisal Cycle', group: '8. Configuration', inc: 'INC-2' },
  'MN-8.3': { path: '/config/access', label: 'Access Management', group: '8. Configuration', inc: 'INC-1' },
  'MN-8.4': { path: '/config/notification', label: 'Notification', group: '8. Configuration', inc: 'INC-2' },
}
