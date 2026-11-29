import { useNavigate } from 'react-router'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { useAuth } from '@/data/auth'
import { errorText } from '@/data/api'
import { createPolicy, type Policy, type PolicyIn, savePolicy, usePolicy } from '@/data/policies'
import PolicyForm from '@/components/config/PolicyForm'
import FormDrawer from '@/components/ds/FormDrawer'
import { Skeleton } from '@/components/ui/skeleton'

/** What the drawer opens: a new policy, a clone of policy `from`, or the policy to edit. */
export type PolicyDrawerOpen = { mode: 'new' } | { mode: 'clone'; from: string } | { mode: 'edit'; policy: Policy } | null

export const policyToForm = (p: Policy): PolicyIn => ({
  policy_name: p.policy_name, description: p.description, appraisal_year: p.appraisal_year, campuses: p.campuses,
  self_weight: p.self_weight, self_ext_max_days: p.self_ext_max_days, l1_late_last_date: p.l1_late_last_date,
  goal_lock_days: p.goal_lock_days, goal_resubmit_days: p.goal_resubmit_days, change_reason: '',
})

/** Default values of a new policy = the "Mặc định (POL-2026)" column of docx 5.1.2, for the year of the system date. */
function blank(year: number): PolicyIn {
  return { policy_name: '', description: '', appraisal_year: year, campuses: [], self_weight: 30,
    self_ext_max_days: 5, l1_late_last_date: `${year}-12-15`, goal_lock_days: 30, goal_resubmit_days: 7, change_reason: 'Tạo mới' }
}

/** Tạo policy / Clone / Sửa of menu 8.1 in one drawer (decision 0013 A3). The code is made on save (BR-35.11: POL-<năm>,
 *  then -02 ...); a new policy is always Inactive (BR-35.2) and opens on its page. Clone copies every field with a new
 *  name. Editing: fields locked by the stage the policy is used in come disabled with the reason (locked_fields). */
export default function PolicyDrawer({ open, onClose }: { open: PolicyDrawerOpen; onClose: () => void }) {
  const from = open?.mode === 'clone' ? open.from : undefined
  const src = usePolicy(from)
  const editing = open?.mode === 'edit' ? open.policy : null
  const { me } = useAuth()
  const navigate = useNavigate()
  const qc = useQueryClient()
  const year = Number((me?.today ?? '2026').slice(0, 4))
  const submit = async (v: PolicyIn) => {
    const r = editing ? await savePolicy(editing.policy_code, v) : await createPolicy({ ...v, cloned_from: from ?? null })
    if (r.error) toast.error(errorText(r.error))
    else {
      toast.success(editing ? `Đã lưu ${editing.policy_code} (v${r.data?.version})` : `Đã tạo ${r.data?.policy_code} (Inactive)`)
      ;['policies', 'policy', 'policy-history', 'cycle'].forEach((k) => qc.invalidateQueries({ queryKey: [k] }))
      onClose()
      if (!editing) navigate(`/config/policy/${encodeURIComponent(r.data!.policy_code)}`)
    }
    return r
  }
  const title = editing ? `Sửa ${editing.policy_code}` : from ? `Clone ${from}` : 'Tạo policy'
  return (
    <FormDrawer open={!!open} onClose={onClose} size="lg" title={title}
      description={editing ? 'Mỗi lần lưu là một version mới ở tab History (BR-35.9).' : 'Policy mới ở Inactive; bật khi sẵn sàng và không trùng campus với policy Active cùng năm (BR-35.2, BR-35.3).'}>
      {from && src.isLoading && <Skeleton className="h-96 w-full" />}
      {from && src.isError && <p className="text-sm text-destructive">Không mở được policy nguồn {from}: {errorText(src.error)}</p>}
      {editing && (
        <PolicyForm key={`${editing.policy_code}-${editing.version}`} initial={policyToForm(editing)} code={editing.policy_code} locked={editing.locked_fields}
          fixedCampuses={editing.fixed_campuses} stamps={editing} submitLabel="Lưu policy" onSubmit={submit} onCancel={onClose} />
      )}
      {open && !editing && (!from || src.data) && (
        <PolicyForm key={from ?? 'new'} submitLabel={from ? 'Tạo bản clone' : 'Tạo policy'} onSubmit={submit} onCancel={onClose}
          initial={src.data ? { ...policyToForm(src.data), policy_name: `${src.data.policy_name} (bản sao)`, cloned_from: from, change_reason: `Clone từ ${from}` } : blank(year)} />
      )}
    </FormDrawer>
  )
}
