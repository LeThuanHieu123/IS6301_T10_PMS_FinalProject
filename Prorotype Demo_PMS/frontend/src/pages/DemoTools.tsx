import { useEffect, useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router'
import { toast } from 'sonner'
import { api, errorText } from '@/data/api'
import { useAuth } from '@/data/auth'
import { generateYearEnd } from '@/data/yearend'
import { fmt } from '@/lib/format'
import PageHeader from '@/components/PageHeader'
import Combobox from '@/components/ds/Combobox'
import FormField from '@/components/ds/FormField'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'

/** Demo tools (approved zone, only in demo mode): system clock, scenarios, reset, switch user, the Year-End generator (CR-001). */
export default function DemoTools() {
  const { me, signIn } = useAuth()
  const qc = useQueryClient()
  const [date, setDate] = useState(me?.today ?? '')
  useEffect(() => {
    if (me?.today) setDate(me.today)
  }, [me?.today])
  const [busy, setBusy] = useState(false)
  const [who, setWho] = useState('')
  const scenarios = useQuery({ queryKey: ['scenarios'], queryFn: async () => (await api.GET('/api/demo/scenarios')).data ?? [] })
  const accounts = useQuery({ queryKey: ['demo-accounts'], queryFn: async () => (await api.GET('/api/demo/accounts')).data ?? [] })
  const caseStudy = (scenarios.data ?? []).filter((s) => s.group === 'case_study')
  const standard = (scenarios.data ?? []).filter((s) => s.group !== 'case_study')

  const refresh = () => qc.invalidateQueries()
  const run = async (label: string, fn: () => Promise<{ error?: unknown }>) => {
    setBusy(true)
    const { error } = await fn()
    setBusy(false)
    if (error) toast.error(errorText(error))
    else {
      toast.success(label)
      refresh()
    }
  }

  const switchTo = async () => {
    const { data, error } = await api.POST('/api/demo/switch-user', { body: { username: who } })
    if (error || !data) return toast.error(errorText(error))
    await signIn(data.token)
    toast.success('Đã đổi tài khoản')
  }

  return (
    <div className="max-w-5xl space-y-5">
      <PageHeader title="Demo tools" description="Vùng riêng ngoài 8 menu, chỉ có khi bật demo mode." />
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader><CardTitle>Đồng hồ demo</CardTitle><CardDescription>Chỉ chạy tới; muốn lùi thì reset-demo. Mỗi ngày đi qua đều chạy job theo thứ tự.</CardDescription></CardHeader>
          <CardContent className="space-y-3">
            <Label htmlFor="d">Ngày hệ thống mới</Label>
            <Input id="d" type="date" value={date} onChange={(e) => setDate(e.target.value)} />
            <Button disabled={busy || !date} onClick={() => run(`Đã chạy tới ${fmt(date)}`, () => api.POST('/api/demo/clock', { body: { date } }))}>Chạy tới ngày này</Button>
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>Đổi tài khoản</CardTitle><CardDescription>Đăng nhập thẳng bằng tài khoản khác (chỉ ở demo mode).</CardDescription></CardHeader>
          <CardContent className="space-y-3">
            <FormField id="demo-who" label="Tài khoản">
              <Combobox id="demo-who" value={who} onChange={setWho} placeholder="Chọn tài khoản" searchLabel="Tìm tên, mã, campus"
                options={(accounts.data ?? []).map((a) => ({ value: a.username, label: `${a.full_name} · ${a.emp_code}`, sub: `${a.org_code} · ${a.designation}` }))} />
            </FormField>
            <Button disabled={!who} onClick={switchTo}>Đổi sang tài khoản này</Button>
          </CardContent>
        </Card>
        <Card className="md:col-span-2">
          <CardHeader>
            <CardTitle>Case study: Giáo viên (dùng khi quay video demo)</CardTitle>
            <CardDescription>Mỗi bước dựng lại dữ liệu từ đầu tới hết bước đó; chạy theo thứ tự B1 → B5.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2">
            {caseStudy.map((s) => (
              <div key={s.code} className="flex items-center justify-between gap-3 rounded-lg border p-3">
                <div className="min-w-0 text-sm">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-medium">{s.code}</span>
                    <span className="text-xs text-muted-foreground tabular-nums">{fmt(s.target_date)}</span>
                  </div>
                  <div className="text-muted-foreground">{s.title}</div>
                </div>
                <Button size="sm" variant="outline" disabled={busy}
                  onClick={() => run(`Đã dựng ${s.code}`, () => api.POST('/api/demo/scenarios/{code}', { params: { path: { code: s.code } } }))}>Chạy</Button>
              </div>
            ))}
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>Scenario</CardTitle><CardDescription>Luôn bắt đầu bằng reset-demo, rồi chạy thao tác thật tới ngày đích.</CardDescription></CardHeader>
          <CardContent className="space-y-2">
            {standard.map((s) => (
              <div key={s.code} className="flex items-center justify-between gap-3 rounded-lg border p-3">
                <div className="text-sm"><div className="font-medium">{s.code}</div><div className="text-muted-foreground">{s.title}</div></div>
                <Button size="sm" variant="outline" disabled={busy}
                  onClick={() => run(`Đã dựng ${s.code}`, () => api.POST('/api/demo/scenarios/{code}', { params: { path: { code: s.code } } }))}>Chạy</Button>
              </div>
            ))}
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>Reset demo</CardTitle><CardDescription>Xóa dữ liệu, dựng lại schema, nạp dữ liệu mẫu từ file master data xlsx, đồng hồ về 01/01/2026.</CardDescription></CardHeader>
          <CardContent className="space-y-3">
            <Button variant="destructive" disabled={busy} onClick={() => window.confirm('Reset demo sẽ xóa mọi dữ liệu đã thao tác và đưa đồng hồ về 01/01/2026. Tiếp tục?') && run('Đã reset demo', () => api.POST('/api/demo/reset'))}>Reset demo</Button>
            <div><Link className="inline-flex min-h-6 items-center text-sm font-medium text-primary hover:underline" to="/demo/layouts">Xem 4 khuôn trang (wireframe)</Link></div>
            <div><Link className="inline-flex min-h-6 items-center text-sm font-medium text-primary hover:underline" to="/demo/design-system">Design system (màu, chữ, nút, bộ lọc, bảng, trạng thái)</Link></div>
            <div><Link className="inline-flex min-h-6 items-center text-sm font-medium text-primary hover:underline" to="/demo/hrms">HRMS giả lập (nghỉ việc, đổi Reports To, TS-33)</Link></div>
            <div><Link className="inline-flex min-h-6 items-center text-sm font-medium text-primary hover:underline" to="/demo/achievements">Achievement giả lập (số của KPI Automation, nút Đồng bộ)</Link></div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader><CardTitle>Sinh đánh giá Year-End cho nhân viên còn lại</CardTitle><CardDescription>Sau khi tự đánh giá mẫu một nhân viên và
            đổi ngày demo: mọi goal sheet 2026 còn mở được tự đánh giá (khi còn hạn) và L1 đánh giá qua đúng luồng, điểm trước chuẩn hóa
            bằng điểm của sheet Calibration_Pool (CR-001). Nhân viên không có L1 hay backup đánh giá thì bỏ qua.</CardDescription></CardHeader>
          <CardContent>
            <Button disabled={busy} onClick={() => run('Đã sinh đánh giá Year-End cho nhân viên còn lại', () => generateYearEnd())}>Sinh đánh giá Year-End</Button>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
