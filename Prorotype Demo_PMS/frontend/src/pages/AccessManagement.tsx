import { useMemo, useState } from 'react'
import { SearchX, UserPlus } from 'lucide-react'
import { type Account, useAccounts, useRoleScopes } from '@/data/access'
import { useAuth } from '@/data/auth'
import { errorText } from '@/data/api'
import { fold } from '@/lib/format'
import { useStampFilter } from '@/lib/useStampFilter'
import { ROLE_LABEL } from '@/lib/roles'
import { STATES } from '@/lib/status.generated'
import AccountDrawer from '@/components/access/AccountDrawer'
import AccountTable from '@/components/access/AccountTable'
import PageHeader from '@/components/PageHeader'
import RoleScopes from '@/components/access/RoleScopes'
import EmptyState from '@/components/ds/EmptyState'
import FilterBar, { type FilterField } from '@/components/ds/FilterBar'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import SearchBox from '@/components/ds/SearchBox'
import StatusTabs, { statusTabs } from '@/components/ds/StatusTabs'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

const ALL = { value: '', label: 'Tất cả' }

/** Menu 8.3 Access Management: Corporate HR every account, Campus HR the accounts of his campus (CR-010, DR-46);
 *  the backend checks PM-03 and the scope on every call.
 *  List frame of CR-013: status tabs (Active / Locked), search + "Bộ lọc" (role) + Tạo tài khoản, table, page foot. */
export default function AccessManagement() {
  const accounts = useAccounts()
  const { me } = useAuth()
  const campusHr = !me?.roles.includes('CHR')
  const scopes = useRoleScopes()
  const [open, setOpen] = useState<Account | 'new' | null>(null)
  const [q, setQ] = useState('')
  const [role, setRole] = useState('')
  const [status, setStatus] = useState('')
  const all = useMemo(() => accounts.data ?? [], [accounts.data])
  const stamp = useStampFilter(all)
  const fields: FilterField[] = [
    { key: 'role', label: 'Role hiện có', value: role, onChange: setRole,
      options: [ALL, ...[...new Set(all.flatMap((a) => a.roles))].map((r) => ({ value: r, label: ROLE_LABEL[r] ?? r }))] },
    ...stamp.fields,
  ]
  const found = useMemo(() => {
    const s = fold(q.trim())
    return all.filter((a) => (!s || fold(`${a.username} ${a.full_name} ${a.emp_code} ${a.org_code}`).includes(s)) && (!role || a.roles.includes(role)) && stamp.match(a))
  }, [all, q, role, stamp.key]) // eslint-disable-line react-hooks/exhaustive-deps
  const rows = found.filter((a) => !status || a.status === status)
  return (
    <div className="space-y-5">
      <PageHeader title="Access Management" count={accounts.isSuccess ? `${rows.length} tài khoản` : undefined}
        description={campusHr ? `Tài khoản PMS của ${me?.org_code}.` : 'Tài khoản PMS của mọi campus.'} />
      <Tabs defaultValue="accounts">
        <TabsList>
          <TabsTrigger value="accounts">Tài khoản</TabsTrigger>
          <TabsTrigger value="scopes">Phạm vi dữ liệu của role</TabsTrigger>
        </TabsList>
        <TabsContent value="accounts" className="pt-3">
          <ListPanel
            tabs={accounts.isSuccess && <StatusTabs label="Lọc theo status" items={statusTabs(found, STATES['User Account'], (a) => a.status)} value={status} onChange={setStatus} />}
            toolbar={<FilterBar fields={fields} onReset={() => { setRole(''); stamp.reset() }}
              search={<SearchBox value={q} onChange={setQ} label="Tìm tài khoản" placeholder="Tìm username, tên, mã, đơn vị…" />}
              aside={<Button onClick={() => setOpen('new')}><UserPlus className="size-4" />Tạo tài khoản</Button>} />}>
            {accounts.isError && <PanelNote><p className="text-sm text-destructive">Không tải được danh sách tài khoản: {errorText(accounts.error)}</p></PanelNote>}
            {accounts.isLoading && <PanelNote><div className="space-y-2">{[0, 1, 2, 3, 4, 5].map((i) => <Skeleton key={i} className="h-12 w-full" />)}</div></PanelNote>}
            {accounts.isSuccess && (rows.length === 0
              ? <EmptyState bare icon={SearchX} title="Không có tài khoản nào khớp" text="Thử đổi tab status, bỏ bớt bộ lọc hoặc đổi từ khóa tìm." />
              : <AccountTable rows={rows} resetKey={`${status}|${q}|${role}|${stamp.key}`} onEdit={setOpen} />)}
          </ListPanel>
        </TabsContent>
        <TabsContent value="scopes" className="pt-3">{scopes.data && <RoleScopes data={scopes.data} />}</TabsContent>
      </Tabs>
      <AccountDrawer open={open} onClose={() => setOpen(null)} />
    </div>
  )
}
