import { type FormEvent, useState } from 'react'
import { Plus } from 'lucide-react'
import { toast } from 'sonner'
import { useAuth } from '@/data/auth'
import { CAMPUSES } from '@/lib/campuses'
import { CODE_PLACEHOLDER } from '@/lib/field'
import { fmt } from '@/lib/format'
import FieldList from '@/components/ds/FieldList'
import FormField from '@/components/ds/FormField'
import MultiSelect from '@/components/ds/MultiSelect'
import PersonCell from '@/components/ds/PersonCell'
import FormDrawer, { FormActions } from '@/components/ds/FormDrawer'
import RowActions from '@/components/ds/RowActions'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Switch } from '@/components/ui/switch'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

/** Form samples of the Design system page (Demo tools), split out to keep files short (reviewer CR008_1 finding 4):
 *  drawer form, switch in a table, row actions, date field, read-only fields. Rules: standard sections 6 and 9.
 *  Sample data only; nothing is saved. */

const BOX = 'rounded-xl border bg-card p-5 shadow-xs'

/** Create / edit: a FormDrawer with a title, one sentence, fields, then "Hủy" + the main button named after the job.
 *  Every field of the record is a field (CR-010): the code made by the system is a disabled input with a placeholder,
 *  several choices are a MultiSelect. */
export function DrawerSample() {
  const { me } = useAuth()
  const today = me?.today ?? ''
  const [open, setOpen] = useState(false)
  const [name, setName] = useState('')
  const [err, setErr] = useState('')
  const [campuses, setCampuses] = useState<string[]>([])
  const close = () => { setOpen(false); setName(''); setErr(''); setCampuses([]) }
  const save = (e: FormEvent) => {
    e.preventDefault()
    if (!name.trim()) return setErr('Nhập tên policy.')
    toast.success(`Đã lưu policy "${name.trim()}" (mẫu, không lưu thật)`)
    close()
  }
  return (
    <div className={BOX}>
      <Button onClick={() => setOpen(true)}><Plus className="size-4" />Tạo policy (mẫu)</Button>
      <FormDrawer open={open} onClose={close} size="sm" title="Tạo policy" description="Một câu nói form này làm gì. Đây là mẫu, không lưu gì.">
          <form onSubmit={save} className="grid gap-4">
            <FormField id="ds-code" label="Mã policy" note="Hệ thống sinh khi lưu, không ai nhập">
              <Input id="ds-code" disabled className="font-mono" placeholder={CODE_PLACEHOLDER} aria-describedby="ds-code-msg" />
            </FormField>
            <div className="space-y-1.5">
              <Label htmlFor="ds-name">Tên policy</Label>
              <Input id="ds-name" value={name} aria-invalid={!!err} aria-describedby={err ? 'ds-name-err' : undefined}
                onChange={(e) => { setName(e.target.value); setErr('') }} />
              {err && <p id="ds-name-err" className="text-sm text-destructive">{err}</p>}
            </div>
            <FormField id="ds-campuses" label="Campus áp dụng (chọn nhiều)">
              <MultiSelect id="ds-campuses" placeholder="Chọn campus" value={campuses} onChange={setCampuses}
                options={CAMPUSES.map((c) => ({ value: c, label: c, disabled: c === 'C05', hint: c === 'C05' ? 'Ví dụ lựa chọn bị khóa, kèm lý do' : undefined }))} />
            </FormField>
            <div className="space-y-1.5">
              <Label htmlFor="ds-date">Ngày hiệu lực</Label>
              <Input id="ds-date" type="date" defaultValue={today} />
              <p className="text-xs text-muted-foreground">Mặc định là ngày hệ thống ({today ? fmt(today) : '—'}), không lấy đồng hồ máy.</p>
            </div>
            <FormActions>
              <Button type="button" variant="outline" onClick={close}>Hủy</Button>
              <Button type="submit">Tạo policy</Button>
            </FormActions>
          </form>
      </FormDrawer>
    </div>
  )
}

const PEOPLE = [
  { code: 'MẪU-01', name: 'Nguyễn Hoàng Anh', status: 'Active', actions: [['edit', 'Sửa']] },
  { code: 'MẪU-02', name: 'Trần Mỹ Linh', status: 'Active', actions: [['edit', 'Sửa'], ['lock', 'Khóa']] },
]

/** Switch inside a table (label for screen readers, toast after the change) and the ⋮ row menu (CR-013). */
export function SwitchTableSample() {
  const [on, setOn] = useState<Record<string, boolean>>({ 'MẪU-01': true, 'MẪU-02': false })
  const toggle = (code: string, v: boolean) => {
    setOn((s) => ({ ...s, [code]: v }))
    toast.success(`${code}: PMS eligible = ${v ? 'Y' : 'N'} (mẫu)`)
  }
  return (
    <Table>
      <TableHeader>
        <TableRow><TableHead>Nhân viên</TableHead><TableHead>PMS eligible</TableHead><TableHead>Trạng thái</TableHead><TableHead className="w-16"><span className="sr-only">Thao tác</span></TableHead></TableRow>
      </TableHeader>
      <TableBody>
        {PEOPLE.map((p) => (
          <TableRow key={p.code}>
            <TableCell><PersonCell name={p.name} sub={<span className="font-mono">{p.code}</span>} /></TableCell>
            <TableCell>
              <div className="flex items-center gap-2">
                <Switch checked={on[p.code]} onCheckedChange={(v) => toggle(p.code, v)} aria-label={`PMS eligible ${p.name}`} />
                <span>{on[p.code] ? 'Y' : 'N'}</span>
              </div>
            </TableCell>
            <TableCell><StatusBadge status={p.status} /></TableCell>
            <TableCell>
              <RowActions label={p.name} actions={p.actions.map(([key, label]) => ({
                key, label, tone: key === 'lock' ? 'destructive' as const : 'default' as const, onClick: () => toast.info(`${label}: ${p.name} (mẫu)`),
              }))} />
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  )
}

/** On a detail page (not a form), read-only values (e.g. policy parameters in 8.2) are label – value text. Inside a
 *  create / edit form every field stays a field and a locked one is disabled (CR-010). Dates are dd/mm/yyyy. */
export function ReadOnlySample() {
  return (
    <div className={BOX}>
      <FieldList rows={[
        ['Chu kỳ (mẫu)', '2026'],
        ['Mở tự đánh giá (mẫu)', fmt('2026-06-01')],
        ['Đóng Mid-Year (mẫu)', fmt('2026-07-31')],
        ['Nguồn', 'Appraisal Policy, chỉ đọc ở màn hình này'],
      ]} />
    </div>
  )
}
