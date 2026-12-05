import { useState } from 'react'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Link } from 'react-router'
import { RefreshCw } from 'lucide-react'
import { toast } from 'sonner'
import { api, errorText, unwrap } from '@/data/api'
import { fmtAt } from '@/lib/stamps'
import { num } from '@/lib/progress'
import Combobox from '@/components/ds/Combobox'
import FormField from '@/components/ds/FormField'
import PageHeader from '@/components/PageHeader'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

/** Demo tools · Achievement giả lập (only in demo mode; brief INC-06 screen 5). Stands for the outside systems (LMS, CRM,
 *  helpdesk, máy chấm công…) of the KPIs with Auto Rating On: write a Mid-Year or Year-End number (INC-7a) for one KPI of one
 *  goal sheet, then "Đồng bộ Mid-Year" / "Đồng bộ Year-End" copies the latest numbers of that round into the boxes nobody
 *  typed yet and not submitted yet (BR-18.1, design 04 §6).
 *  Same frame as the HRMS mock (Demo tools zone, outside the 8 menus). */
export default function DemoAchievements() {
  const qc = useQueryClient()
  const feed = useQuery({ queryKey: ['demo-feed'], queryFn: () => unwrap(api.GET('/api/demo/achievements')) })
  const [gs, setGs] = useState('')
  const [kpi, setKpi] = useState('')
  const [value, setValue] = useState('')
  const [phase, setPhase] = useState<'MY' | 'YE'>('MY')
  const [busy, setBusy] = useState(false)
  const targets = feed.data?.targets ?? []
  const chosen = targets.find((t) => t.goal_sheet_id === gs)
  const write = async () => {
    setBusy(true)
    const { data, error } = await api.POST('/api/demo/achievements', { body: { goal_sheet_id: gs, kpi_code: kpi, phase, value } })
    setBusy(false)
    if (error) return toast.error(errorText(error))
    qc.setQueryData(['demo-feed'], data)
    toast.success(`Đã ghi ${kpi} = ${value} (${phase === 'YE' ? 'Year-End' : 'Mid-Year'}) cho ${gs}. Bấm Đồng bộ ${phase === 'YE' ? 'Year-End' : 'Mid-Year'} để chép vào goal sheet.`)
    setValue('')
  }
  const sync = async (round: 'MY' | 'YE') => {
    setBusy(true)
    const { data, error } = await api.POST('/api/demo/achievements/sync', { body: { phase: round } })
    setBusy(false)
    if (error) return toast.error(errorText(error))
    toast.success(`Đã đồng bộ ${round === 'YE' ? 'Year-End' : 'Mid-Year'}: ${data?.self ?? 0} ô của nhân viên, ${data?.l1 ?? 0} ô của L1`)
    qc.invalidateQueries()
  }
  return (
    <div className="max-w-5xl space-y-5">
      <PageHeader title="Achievement giả lập" description={<>Vùng Demo tools, ngoài 8 menu: số của hệ thống nguồn cho KPI Automation. <Link className="font-medium text-primary hover:underline" to="/demo">← Demo tools</Link></>}
        actions={<>
          <Button variant="outline" disabled={busy} onClick={() => sync('MY')}><RefreshCw className="size-4" />Đồng bộ Mid-Year</Button>
          <Button disabled={busy} onClick={() => sync('YE')}><RefreshCw className="size-4" />Đồng bộ Year-End</Button>
        </>} />
      <Card>
        <CardHeader><CardTitle>Ghi số giả lập</CardTitle><CardDescription>Ô nào bên đó đã tự sửa hoặc đã Submit thì đồng bộ không ghi đè.</CardDescription></CardHeader>
        <CardContent className="flex flex-wrap items-end gap-3">
          <FormField id="feed-phase" label="Đợt" required className="w-36">
            <Select value={phase} onValueChange={(v) => setPhase(v as 'MY' | 'YE')}>
              <SelectTrigger id="feed-phase" className="w-full"><SelectValue /></SelectTrigger>
              <SelectContent><SelectItem value="MY">Mid-Year</SelectItem><SelectItem value="YE">Year-End</SelectItem></SelectContent>
            </Select>
          </FormField>
          <FormField id="feed-gs" label="Nhân viên" required className="w-80">
            <Combobox id="feed-gs" searchLabel="Tìm nhân viên" value={gs} onChange={(v) => { setGs(v); setKpi('') }}
              options={targets.map((t) => ({ value: t.goal_sheet_id, label: `${t.full_name} (${t.emp_code})`, sub: t.goal_sheet_id }))} />
          </FormField>
          <FormField id="feed-kpi" label="KPI Automation" required className="w-72">
            <Select value={kpi || undefined} onValueChange={setKpi} disabled={!chosen}>
              <SelectTrigger id="feed-kpi" className="w-full"><SelectValue placeholder="Chọn KPI" /></SelectTrigger>
              <SelectContent>{(chosen?.kpis ?? []).map((k) => <SelectItem key={k.kpi_code} value={k.kpi_code}>{k.kpi_code} · {k.kpi_name}</SelectItem>)}</SelectContent>
            </Select>
          </FormField>
          <FormField id="feed-value" label="Số" required className="w-32">
            <Input id="feed-value" inputMode="decimal" value={value} onChange={(e) => setValue(e.target.value)}
              placeholder={chosen?.kpis.find((k) => k.kpi_code === kpi)?.unit ?? ''} />
          </FormField>
          <Button variant="outline" disabled={busy || !gs || !kpi || !value.trim()} onClick={write}>Ghi số giả lập</Button>
        </CardContent>
      </Card>
      <Card>
        <CardHeader><CardTitle>Số đã nhận từ hệ thống nguồn</CardTitle></CardHeader>
        <CardContent>
          <Table>
            <TableHeader><TableRow><TableHead>#</TableHead><TableHead>Nhân viên</TableHead><TableHead>Goal sheet</TableHead><TableHead>KPI</TableHead>
              <TableHead>Đợt</TableHead><TableHead>Số</TableHead><TableHead>Nguồn</TableHead><TableHead>Ngày ghi</TableHead><TableHead>Đã đồng bộ</TableHead></TableRow></TableHeader>
            <TableBody>
              {(feed.data?.rows ?? []).map((r, i) => (
                <TableRow key={r.id}>
                  <TableCell className="tabular-nums">{i + 1}</TableCell><TableCell>{r.full_name ?? '—'}</TableCell>
                  <TableCell className="font-mono text-sm">{r.goal_sheet_id}</TableCell><TableCell className="font-mono text-sm">{r.kpi_code}</TableCell>
                  <TableCell>{r.phase}</TableCell><TableCell className="tabular-nums">{num(r.value)}</TableCell>
                  <TableCell className="text-muted-foreground">{r.source}</TableCell><TableCell>{fmtAt(r.recorded_at)}</TableCell>
                  <TableCell>{r.synced_at ? fmtAt(r.synced_at) : '—'}</TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  )
}
