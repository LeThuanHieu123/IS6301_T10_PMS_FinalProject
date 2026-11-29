import { useEffect, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText, fieldErrors } from '@/data/api'
import { reassignGoals, useGoalSheet } from '@/data/goals'
import FormDrawer, { FormActions } from '@/components/ds/FormDrawer'
import FormField from '@/components/ds/FormField'
import { StampFields } from '@/components/ds/Stamps'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

type Props = { id: string | null; onClose: () => void }

/** "Giao lại template" (SP3 Manually Re-Assign Goal, BR-14.1, PM-16): a goal sheet Exception "trùng template" gets the
 *  template picked among the ones that fit, from the bản đang dùng of the campus. Fields of the record shown locked
 *  (standard section 9); a template without bản đang dùng at the campus is listed but cannot be picked. */
export default function ReassignDrawer({ id, onClose }: Props) {
  const q = useGoalSheet(id ?? '')
  const qc = useQueryClient()
  const [pick, setPick] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  useEffect(() => { setPick(''); setErrors({}) }, [id])
  const d = q.data
  const chosen = d?.choices.find((c) => c.template_code === pick)
  const save = async () => {
    if (!d) return
    if (!pick) { setErrors({ template_code: 'Chọn một template' }); return }
    setBusy(true)
    const { error } = await reassignGoals(d.goal_sheet_id, pick, d.revision)
    setBusy(false)
    if (error) { setErrors(fieldErrors(error)); toast.error(errorText(error)); return }
    toast.success(`Đã giao ${pick} cho ${d.full_name}`)
    qc.invalidateQueries({ queryKey: ['goal-sheets'] })
    qc.invalidateQueries({ queryKey: ['goal-sheet', d.goal_sheet_id] })
    onClose()
  }
  return (
    <FormDrawer open={!!id} onClose={onClose} size="md" title="Giao lại template"
      description="Nhân viên khớp hơn một template: chọn một template, hệ thống giao goal sheet từ bản đang dùng của campus (BR-14.1).">
      {q.isError && <p className="text-sm text-destructive">Không mở được goal sheet: {errorText(q.error)}</p>}
      {d && (
        <div className="space-y-5">
          <div className="grid grid-cols-2 gap-4">
            <FormField id="ra-code" label="Mã goal sheet"><Input id="ra-code" value={d.goal_sheet_id} disabled /></FormField>
            <FormField id="ra-emp" label="Nhân viên"><Input id="ra-emp" value={`${d.emp_code} · ${d.full_name}`} disabled /></FormField>
            <FormField id="ra-des" label="Chức danh"><Input id="ra-des" value={d.designation} disabled /></FormField>
            <FormField id="ra-org" label="Campus"><Input id="ra-org" value={d.org_code} disabled /></FormField>
          </div>
          <FormField id="ra-tpl" label="Template" required error={errors.template_code}
            note={chosen ? `${chosen.source_version} · ${chosen.kra_count} KRA · ${chosen.kpi_count} KPI` : d.exception_note ?? undefined}>
            <Select value={pick} onValueChange={(v) => { setPick(v); setErrors({}) }}>
              <SelectTrigger id="ra-tpl" className="w-full" aria-invalid={!!errors.template_code}><SelectValue placeholder="Chọn template" /></SelectTrigger>
              <SelectContent>
                {d.choices.map((c) => (
                  <SelectItem key={c.template_code} value={c.template_code} disabled={!!c.blocked}>
                    {c.template_code}{c.blocked ? ` · ${c.blocked}` : ` · ${c.kpi_count} KPI`}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </FormField>
          <StampFields value={d} idPrefix="ra" />
        </div>
      )}
      <FormActions>
        <Button variant="outline" onClick={onClose}>Hủy</Button>
        <Button disabled={busy || !d} onClick={save}>Giao</Button>
      </FormActions>
    </FormDrawer>
  )
}
