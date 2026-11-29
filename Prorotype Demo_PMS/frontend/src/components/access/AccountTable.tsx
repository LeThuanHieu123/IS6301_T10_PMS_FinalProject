import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { type Account, lockAccount, unlockAccount } from '@/data/access'
import { ROLE_LABEL } from '@/lib/roles'
import ChipList from '@/components/ds/ChipList'
import DataTable, { type Column } from '@/components/ds/DataTable'
import PersonCell from '@/components/ds/PersonCell'
import RowActions, { type RowAction } from '@/components/ds/RowActions'
import { stampColumns } from '@/components/ds/Stamps'
import StatusBadge from '@/components/StatusBadge'

/** A username may break before "@" when the table is short of room (1280 px laptop), never in the middle of a word. */
function breakable(username: string) {
  const at = username.indexOf('@')
  return at < 0 ? username : <>{username.slice(0, at)}<wbr />{username.slice(at)}</>
}

/** 8.3 account list (CR-013 table): person (code · unit · username under the name), roles and campuses as chips, status
 *  badge, ⋮ with Sửa / Khóa / Mở khóa from allowed_actions. An account Campus HR leaves to Corporate HR (DR-46) shows
 *  the reason inside the ⋮ menu; Tạo and Cập nhật (CR-015 mục 3) before Status, "Thao tác" last (CR-016 mục 2). The
 *  manual roles and Ghi chú are in the drawer "Sửa". */
export default function AccountTable({ rows, resetKey, onEdit }: { rows: Account[]; resetKey: unknown; onEdit: (a: Account) => void }) {
  const qc = useQueryClient()
  const act = async (label: string, call: Promise<{ error?: unknown }>) => {
    const { error } = await call
    if (error) return toast.error(errorText(error))
    toast.success(label)
    qc.invalidateQueries({ queryKey: ['accounts'] })
  }
  const names = (codes: string[]) => codes.map((r) => ROLE_LABEL[r] ?? r)
  const actions = (a: Account): RowAction[] => [
    ...(a.allowed_actions.includes('edit_roles') ? [{ key: 'edit', label: 'Sửa', onClick: () => onEdit(a) }] : []),
    ...(a.allowed_actions.includes('unlock') ? [{ key: 'unlock', label: 'Mở khóa', onClick: () => act(`Đã mở khóa ${a.username}`, unlockAccount(a.username)) }] : []),
    ...(a.allowed_actions.includes('lock') ? [{ key: 'lock', label: 'Khóa', tone: 'destructive' as const, onClick: () => act(`Đã khóa ${a.username}`, lockAccount(a.username)) }] : []),
  ]
  const columns: Column<Account>[] = [
    { key: 'person', header: 'Nhân viên', cell: (a) => (
      <PersonCell name={a.full_name} sub={<><span className="font-mono">{a.emp_code}</span> · {a.org_code} · {breakable(a.username)}{a.employee_status !== 'Active' ? ' · HRMS: đã nghỉ việc' : ''}</>} />
    ) },
    { key: 'roles', header: 'Role', width: '10.5rem', cell: (a) => <ChipList items={names(a.roles)} /> },
    { key: 'campuses', header: 'Campus phụ trách', width: '7.5rem', cell: (a) => <ChipList items={a.campuses} /> },
    ...stampColumns<Account>(),
    { key: 'status', header: 'Status', width: '7.5rem', cell: (a) => <StatusBadge entity="User Account" status={a.status} /> },
  ]
  return (
    <DataTable label="Danh sách tài khoản" rows={rows} columns={columns} rowKey={(a) => a.username} resetKey={resetKey}
      actions={(a) => <RowActions label={a.username} actions={actions(a)} note={a.protected ?? undefined} />} />
  )
}
