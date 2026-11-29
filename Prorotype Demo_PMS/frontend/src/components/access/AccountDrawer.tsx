import { useEffect, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText, fieldErrors } from '@/data/api'
import { type Account, type Campus, type ManualRole, createAccount, editRoles } from '@/data/access'
import { useAuth } from '@/data/auth'
import { useDirectory } from '@/data/org'
import { CAMPUSES } from '@/lib/campuses'
import Combobox from '@/components/ds/Combobox'
import FormDrawer, { FormActions } from '@/components/ds/FormDrawer'
import RichTextEditor from '@/components/ds/RichTextEditor'
import { StampFields } from '@/components/ds/Stamps'
import FormField from '@/components/ds/FormField'
import MultiSelect, { type MultiOpt } from '@/components/ds/MultiSelect'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

const ROLES: [ManualRole, string][] = [['CHR', 'Corporate HR'], ['CAHR', 'Campus HR']]

/** Tạo tài khoản (open = 'new') or Sửa the manual roles of one (open = account), in a drawer (decision 0013 A3). L1 / Employee are not here:
 *  the system assigns them. Campus phụ trách only for Corporate HR. Form standard section 9 (CR-010): every field is a
 *  field (employee and username disabled when editing), one choice = Combobox, several choices = MultiSelect.
 *  What may be ticked comes from the backend (allowed_actions); Campus HR never gives Corporate HR (DR-46). */
export default function AccountDrawer({ open, onClose }: { open: Account | 'new' | null; onClose: () => void }) {
  const qc = useQueryClient()
  const { me } = useAuth()
  const editing = open && open !== 'new' ? open : null
  const [emp, setEmp] = useState('')
  const [roles, setRoles] = useState<ManualRole[]>([])
  const [campuses, setCampuses] = useState<Campus[]>([])
  const [note, setNote] = useState('')
  const [noteError, setNoteError] = useState<string>()
  const candidates = useDirectory({ has_account: false, status: 'Active' })
  useEffect(() => {
    setEmp('')
    setRoles((editing?.manual_roles ?? []) as ManualRole[])
    setCampuses((editing?.campuses ?? []) as Campus[])
    setNote(editing?.note ?? '')
    setNoteError(undefined)
  }, [open]) // eslint-disable-line react-hooks/exhaustive-deps

  // Decision 0008 (AC-13), DR-46: the backend says which roles may change (allowed_actions); a new account follows the
  // role of the person creating it (only Corporate HR gives Corporate HR).
  const lockedRole = (code: ManualRole): string | undefined => {
    const has = !!editing?.manual_roles.includes(code)
    if (code === 'CHR' && !has && !(editing ? editing.allowed_actions.includes('assign_chr') : me?.roles.includes('CHR'))) return 'Chỉ Corporate HR gán role này'
    if (!editing) return undefined
    if (code === 'CHR' && has && !editing.allowed_actions.includes('remove_chr')) return 'Không bỏ được: chính bạn hoặc Corporate HR cuối cùng'
    if (code === 'CAHR' && !has && !editing.allowed_actions.includes('assign_cahr')) return 'Chỉ cho nhân viên thuộc campus'
    return undefined
  }
  const roleOpts: MultiOpt[] = ROLES.map(([code, label]) => ({ value: code, label, disabled: !!lockedRole(code), hint: lockedRole(code) }))
  const save = async () => {
    const c = roles.includes('CHR') ? campuses : []
    const { error } = editing ? await editRoles(editing.username, roles, c, note) : await createAccount(emp, roles, c, note)
    const why = error ? fieldErrors(error).note : undefined
    setNoteError(why)
    if (error) return toast.error(errorText(error))
    toast.success(editing ? `Đã lưu ${editing.username}` : 'Đã tạo tài khoản')
    qc.invalidateQueries({ queryKey: ['accounts'] })
    qc.invalidateQueries({ queryKey: ['employees'] })
    onClose()
  }
  const people = (candidates.data?.rows ?? []).map((r) => ({ value: r.emp_code, label: `${r.emp_code} · ${r.full_name}`, sub: `${r.org_code} · ${r.designation}` }))
  return (
    <FormDrawer open={!!open} onClose={onClose} size="sm" title={editing ? `Sửa ${editing.username}` : 'Tạo tài khoản'}
      description="L1 Manager và Employee do hệ thống tự gán theo Reports To và chức danh.">
      <div className="grid gap-4">
        <FormField id="ad-emp" label="Nhân viên" required note={editing ? undefined : 'Nhân viên Active, chưa có tài khoản'}>
          {editing
            ? <Input id="ad-emp" disabled value={`${editing.emp_code} · ${editing.full_name}`} />
            : <Combobox id="ad-emp" options={people} value={emp} onChange={setEmp} placeholder="Chọn nhân viên" searchLabel="Tìm mã, tên, chức danh"
                empty="Không có nhân viên nào chưa có tài khoản" describedBy="ad-emp-msg" />}
        </FormField>
        <FormField id="ad-username" label="Username" note={editing ? undefined : 'Là email công việc của nhân viên'}>
          <Input id="ad-username" disabled value={editing?.username ?? ''} placeholder="Tự sinh sau khi lưu" aria-describedby={editing ? undefined : 'ad-username-msg'} />
        </FormField>
        <FormField id="ad-roles" label="Role gán tay">
          <MultiSelect id="ad-roles" placeholder="Không có role gán tay" options={roleOpts} value={roles} onChange={(r) => setRoles(r as ManualRole[])} />
        </FormField>
        {roles.includes('CHR') && (
          <FormField id="ad-campuses" label="Campus phụ trách" note="Chỉ để chia việc, không giới hạn quyền (BR-12)">
            <MultiSelect id="ad-campuses" placeholder="Chọn campus" describedBy="ad-campuses-msg" value={campuses}
              onChange={(c) => setCampuses(c as Campus[])} options={CAMPUSES.map((c) => ({ value: c, label: c }))} />
          </FormField>
        )}
        <FormField id="ad-note" label="Ghi chú" error={noteError}>
          <RichTextEditor id="ad-note" max={500} value={note} onChange={setNote} aria-invalid={!!noteError} aria-describedby={noteError ? 'ad-note-msg' : undefined} />
        </FormField>
        <StampFields idPrefix="ad" value={editing} />
      </div>
      <FormActions>
        <Button variant="outline" onClick={onClose}>Hủy</Button>
        <Button disabled={!editing && !emp} onClick={save}>{editing ? 'Lưu tài khoản' : 'Tạo tài khoản'}</Button>
      </FormActions>
    </FormDrawer>
  )
}
