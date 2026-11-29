import { useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { employeeChange, runChangeset, useChangesets, useHrmsLog } from '@/data/hrms'
import { fmt } from '@/lib/format'
import PageHeader from '@/components/PageHeader'
import FormField from '@/components/ds/FormField'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

type Result = { error?: unknown; data?: { changes: unknown[]; locked_accounts: string[] } }

/** Demo tools · HRMS giả lập (only in demo mode). HRMS is outside PMS: these buttons stand for data that HRMS sends. */
export default function DemoHrms() {
  const qc = useQueryClient()
  const sets = useChangesets()
  const log = useHrmsLog()
  const [emp, setEmp] = useState('')
  const [status, setStatus] = useState('same')
  const [boss, setBoss] = useState('')
  const [busy, setBusy] = useState(false)
  const run = async (label: string, call: Promise<Result>) => {
    setBusy(true)
    const { error, data } = await call
    setBusy(false)
    if (error) return toast.error(errorText(error))
    const locked = data?.locked_accounts ?? []
    toast.success(`${label}: ${data?.changes.length ?? 0} thay đổi${locked.length ? ` · tự khóa ${locked.join(', ')}` : ''}`)
    qc.invalidateQueries()
  }
  return (
    <div className="max-w-5xl space-y-5">
      <PageHeader title="HRMS giả lập" description={<>Vùng Demo tools, ngoài 8 menu. Mọi thay đổi ghi nhật ký "nguồn: HRMS (giả lập)". <Link className="font-medium text-primary hover:underline" to="/demo">← Demo tools</Link></>} />
      <Card>
        <CardHeader><CardTitle>Bộ thay đổi dựng sẵn (TS-33)</CardTitle><CardDescription>Chạy theo thứ tự; mỗi bộ chạy một lần, muốn lại thì reset demo.</CardDescription></CardHeader>
        <CardContent className="space-y-2">
          {(sets.data ?? []).map((s) => (
            <div key={s.id} className="flex items-center justify-between gap-3 rounded-lg border p-3">
              <div className="text-sm"><div className="font-medium">{s.title} {s.applied && <Badge variant="secondary">Đã chạy</Badge>}</div><div className="text-muted-foreground">{s.description}</div></div>
              <Button size="sm" disabled={busy || s.applied} onClick={() => run(s.title, runChangeset(s.id))}>Chạy</Button>
            </div>
          ))}
        </CardContent>
      </Card>
      <Card>
        <CardHeader><CardTitle>Đổi Trạng thái / Reports To của một nhân viên</CardTitle><CardDescription>Inactive thì tài khoản PMS tự khóa (BR-30.3). Reports To để trống = không đổi.</CardDescription></CardHeader>
        <CardContent className="flex flex-wrap items-end gap-3">
          <FormField id="hr-emp" label="Mã nhân viên" className="w-36">
            <Input id="hr-emp" placeholder="EMP-040" value={emp} onChange={(e) => setEmp(e.target.value.toUpperCase())} />
          </FormField>
          <FormField id="hr-status" label="Trạng thái" className="w-40">
            <Select value={status} onValueChange={setStatus}>
              <SelectTrigger id="hr-status" className="w-full"><SelectValue /></SelectTrigger>
              <SelectContent><SelectItem value="same">Không đổi</SelectItem><SelectItem value="Active">Active</SelectItem><SelectItem value="Inactive">Inactive</SelectItem></SelectContent>
            </Select>
          </FormField>
          <FormField id="hr-boss" label="Reports To mới" className="w-36">
            <Input id="hr-boss" placeholder="EMP-036" value={boss} onChange={(e) => setBoss(e.target.value.toUpperCase())} />
          </FormField>
          <Button disabled={busy || !emp || (status === 'same' && !boss)}
            onClick={() => run(`HRMS cập nhật ${emp}`, employeeChange(emp, status === 'same' ? null : status as 'Active' | 'Inactive', boss || null))}>Gửi từ HRMS</Button>
        </CardContent>
      </Card>
      <Card>
        <CardHeader><CardTitle>Nhật ký nhận từ HRMS</CardTitle></CardHeader>
        <CardContent>
          <Table>
            <TableHeader><TableRow><TableHead>Ngày</TableHead><TableHead>Bộ</TableHead><TableHead>Nhân viên</TableHead><TableHead>Field</TableHead><TableHead>Cũ</TableHead><TableHead>Mới</TableHead><TableHead>Nguồn</TableHead></TableRow></TableHeader>
            <TableBody>
              {(log.data ?? []).map((c) => (
                <TableRow key={c.id}>
                  <TableCell>{fmt(c.biz_date)}</TableCell><TableCell>{c.changeset}</TableCell><TableCell>{c.emp_code}</TableCell><TableCell>{c.field}</TableCell>
                  <TableCell>{c.old_value ?? '—'}</TableCell><TableCell>{c.new_value ?? '—'}</TableCell><TableCell className="text-muted-foreground">{c.source}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  )
}
