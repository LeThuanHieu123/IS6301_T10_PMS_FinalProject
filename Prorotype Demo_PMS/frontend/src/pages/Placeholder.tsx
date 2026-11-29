import { useLocation } from 'react-router'
import { useAuth } from '@/data/auth'
import { MENU_ROUTES } from '@/lib/menu'
import PageHeader from '@/components/PageHeader'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'

/** Menu screens that later increments build. The menu itself (who sees what) is already real (P3, MN-x.y).
 *  An account without any role sees 1.1 with "chưa có việc" (DR-32; the roles come from the backend). */
export default function Placeholder() {
  const { pathname } = useLocation()
  const { me } = useAuth()
  const r = Object.values(MENU_ROUTES).find((m) => m.path === pathname)
  if (me && me.roles.length === 0 && pathname === MENU_ROUTES['MN-1.1'].path) {
    return (
      <div className="max-w-2xl">
        <PageHeader title="Overview" description="Chưa có việc. Tài khoản chưa có role trong PMS; bạn vẫn xem được tổng quan tổ chức ở 7.1 Org Structure." />
      </div>
    )
  }
  return (
    <div className="max-w-2xl space-y-5">
      <PageHeader title={r?.label ?? 'Trang'} />
      <Alert>
        <AlertTitle>Chưa làm ở bước khung (P3)</AlertTitle>
        <AlertDescription>Màn hình này thuộc {r?.inc ?? '…'} theo plan mục 7. Menu hiện ra đúng theo role của bạn.</AlertDescription>
      </Alert>
    </div>
  )
}
