import PageHeader from '@/components/PageHeader'

// Fallback screen when the backend returns no menu at all. Normally an account without role still gets
// 1.1 and 7.1 (DR-32, spec/menu_access.yaml no_role), so this page should not appear.
export default function NoRole() {
  return (
    <div className="max-w-xl">
      <PageHeader title="Chưa có việc" description="Tài khoản chưa có role nào và không có menu để mở." />
    </div>
  )
}
