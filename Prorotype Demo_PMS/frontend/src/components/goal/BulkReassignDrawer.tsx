import { useEffect, useRef, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { type GoalRow, reassignMany } from '@/data/goals'
import FormDrawer, { FormActions } from '@/components/ds/FormDrawer'
import FormField from '@/components/ds/FormField'
import { Button } from '@/components/ui/button'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

type Props = { rows: GoalRow[]; open: boolean; onClose: () => void; onDone: () => void }

/** "Giao lại template" for several rows "trùng template" at once (SP3 Manually Re-Assign Goal, BR-14.1, PM-16; decision
 *  0022 B3). The templates offered are the ones every chosen person fits; picking one asks the backend first (template
 *  Applied at the campus, 31/07 DR-24, revision DR-05), and one refused row refuses all, nothing saved. */
export default function BulkReassignDrawer({ rows, open, onClose, onDone }: Props) {
  const qc = useQueryClient()
  const [pick, setPick] = useState('')
  const [problem, setProblem] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const latest = useRef('')
  useEffect(() => { if (open) { setPick(''); setProblem(null); latest.current = '' } }, [open])
  const shared = rows.length ? rows[0].candidates.filter((c) => rows.every((r) => r.candidates.includes(c))) : []
  const sheets = rows.map((r) => ({ goal_sheet_id: r.goal_sheet_id ?? '', revision: r.revision }))
  const choose = async (code: string) => {
    setPick(code); setProblem(null); latest.current = code
    const { error } = await reassignMany(sheets, code, true)
    if (error && latest.current === code) setProblem(errorText(error))
  }
  const save = async () => {
    if (!pick) { setProblem('Chọn một template'); return }
    setBusy(true)
    const { error } = await reassignMany(sheets, pick)
    setBusy(false)
    if (error) { setProblem(errorText(error)); toast.error(errorText(error)); return }
    toast.success(`Đã giao ${pick} cho ${rows.length} nhân viên`)
    qc.invalidateQueries({ queryKey: ['goal-sheets'] })
    onDone()
  }
  return (
    <FormDrawer open={open} onClose={onClose} size="md" title="Giao lại template"
      description="Các nhân viên đã chọn khớp hơn một template: chọn một template, hệ thống giao goal sheet từ bản đang dùng của campus (BR-14.1).">
      <div className="space-y-5">
        <FormField id="bra-people" label="Nhân viên đã chọn">
          <ul id="bra-people" className="max-h-64 divide-y overflow-y-auto rounded-lg border">
            {rows.map((r) => (
              <li key={r.goal_sheet_id} className="px-3 py-2 text-sm">
                <div className="font-medium">{r.full_name}</div>
                <div className="text-xs text-muted-foreground">
                  <span className="font-mono">{r.emp_code}</span> · {r.designation} · {r.org_code} · khớp {r.candidates.join(', ')}
                </div>
              </li>
            ))}
          </ul>
        </FormField>
        <FormField id="bra-tpl" label="Template" required error={problem ?? undefined}
          note={shared.length ? 'Chỉ có các template mà mọi nhân viên đã chọn đều khớp.' : 'Các nhân viên đã chọn không có template chung: bỏ bớt dòng rồi làm lại.'}>
          <Select value={pick} onValueChange={choose} disabled={!shared.length}>
            <SelectTrigger id="bra-tpl" className="w-full" aria-invalid={!!problem}><SelectValue placeholder="Chọn template" /></SelectTrigger>
            <SelectContent>
              {shared.map((c) => <SelectItem key={c} value={c}>{c}</SelectItem>)}
            </SelectContent>
          </Select>
        </FormField>
      </div>
      <FormActions>
        <Button variant="outline" onClick={onClose}>Hủy</Button>
        <Button disabled={busy || !pick || !!problem} onClick={save}>Giao</Button>
      </FormActions>
    </FormDrawer>
  )
}
