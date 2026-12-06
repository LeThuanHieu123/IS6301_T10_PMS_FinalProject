import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { closeCycle } from '@/data/normalization'
import ConfirmBox from '@/components/ds/ConfirmBox'
import { useState } from 'react'
import { Link, useParams } from 'react-router'
import { Play, TriangleAlert } from 'lucide-react'
import { useAuth } from '@/data/auth'
import { errorText } from '@/data/api'
import { type Cycle, useCycle, useCycleHistory } from '@/data/cycles'
import { useActivate } from '@/data/useActivate'
import { fmt } from '@/lib/format'
import { FOCUS_RING } from '@/lib/focus'
import { stampText } from '@/lib/stamps'
import { TONE_CLASS } from '@/lib/status'
import CycleDrawer, { type CycleDrawerOpen } from '@/components/config/CycleDrawer'
import CycleTimeline from '@/components/config/CycleTimeline'
import DataTable from '@/components/ds/DataTable'
import FieldList from '@/components/ds/FieldList'
import ListPanel from '@/components/ds/ListPanel'
import RichText from '@/components/ds/RichText'
import RowActions from '@/components/ds/RowActions'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

function PolicyTab({ c }: { c: Cycle }) {
  if (!c.policy) return <p className="text-sm text-muted-foreground">Chưa chốt policy: chu kỳ còn Draft. Lúc kích hoạt, hệ thống chốt Appraisal Policy Active của {c.org_code} năm {c.appraisal_year} (BR-35.5).</p>
  const p = c.policy
  return (
    <div className="space-y-3">
      <p className="text-sm text-muted-foreground">Tham số của policy đã chốt, chỉ đọc. Muốn đổi thì Corporate HR sửa ở 8.1, trước giai đoạn dùng tới tham số đó.</p>
      <FieldList rows={[
        ['Policy', <Link className={`rounded-sm font-medium text-primary hover:underline ${FOCUS_RING}`} to={`/config/policy/${encodeURIComponent(p.policy_code)}`}>{p.policy_code} · {p.policy_name}</Link>],
        ['Chốt lúc', fmt(p.fixed_at.slice(0, 10))],
        ['Self : L1', `${p.self_weight} : ${p.l1_weight}`],
        ['Gia hạn tối đa', `${p.self_ext_max_days} ngày làm việc`],
        ['Hạn đánh giá tối đa L1', fmt(p.l1_late_last_date)],
        ['Số ngày khóa', `${p.goal_lock_days} ngày trước ngày mở Mid-Year`],
        ['Submit lại', `${p.goal_resubmit_days} ngày sau khi được áp lại`],
      ]} />
    </div>
  )
}

function InfoTab({ c }: { c: Cycle }) {
  return (
    <FieldList rows={[
      ['Mã chu kỳ', <span className="font-mono">{c.cycle_code}</span>], ['Tên chu kỳ', c.cycle_name],
      ['Campus', `${c.org_code} · ${c.org_name}`], ['Năm đánh giá', String(c.appraisal_year)],
      ['Thời gian', `${fmt(c.start_date)} – ${fmt(c.end_date)}`], ['Clone từ', c.cloned_from],
      ['Mô tả', <RichText value={c.description} />],
      ['Status', <StatusBadge entity="Appraisal Cycle" status={c.status} />],
      ['Tạo', stampText(c.created)], ['Cập nhật lần cuối', stampText(c.updated)],
    ]} />
  )
}

function HistoryTab({ id }: { id: number }) {
  const h = useCycleHistory(id)
  if (h.isLoading) return <Skeleton className="h-24 w-full" />
  if (h.isError) return <p className="text-sm text-destructive">Không tải được History: {errorText(h.error)}</p>
  if (!h.data?.length) return <p className="text-sm text-muted-foreground">Chưa có dòng History nào cho chu kỳ này.</p>
  const text: Record<string, string> = { create_or_clone_cycle: 'Tạo', activate_cycle: 'Kích hoạt', edit_cycle: 'Sửa mốc', publish_pool: 'Publish campus', close_cycle: 'Đóng chu kỳ' }
  type Entry = NonNullable<typeof h.data>[number]
  return (
    <ListPanel>
      <DataTable<Entry & { n: number }> label="History của chu kỳ" rows={[...(h.data ?? [])].reverse().map((e, n) => ({ ...e, n }))} paged={false} rowKey={(e) => String(e.n)} columns={[
        { key: 'date', header: 'Ngày', width: '8rem', cell: (e) => <span className="tabular-nums">{fmt(e.biz_date)}</span> },
        { key: 'event', header: 'Việc', width: '14rem', cell: (e) => text[e.event] ?? 'Chuyển giai đoạn theo ngày' },
        { key: 'by', header: 'Người làm', width: '12rem', cell: (e) => e.by },
        { key: 'note', header: 'Ghi chú', cell: (e) => e.reason ?? '—' },
        { key: 'status', header: 'Status', width: '14rem', cell: (e) => (e.from_status && e.to_status && e.from_status !== e.to_status ? `${e.from_status} → ${e.to_status}` : e.to_status ?? '—') },
      ]} />
    </ListPanel>
  )
}

/** Menu 8.2, one campus cycle (layout T): ← and header with Kích hoạt and ⋮ (Sửa, Clone → drawer); tabs Thông tin (CR-015:
 *  mô tả, người / thời gian tạo, cập nhật), Mốc thời gian, Policy đã chốt, History. */
export default function CycleDetail() {
  const id = Number(useParams().id)
  const q = useCycle(id)
  const { me } = useAuth()
  const { activate, refused } = useActivate()
  const [drawer, setDrawer] = useState<CycleDrawerOpen>(null)
  const [closing, setClosing] = useState(false)
  const qc = useQueryClient()
  if (q.isLoading) return <Skeleton className="h-96 w-full" />
  if (q.isError || !q.data) return <p className="text-sm text-destructive">Không mở được chu kỳ: {errorText(q.error)}</p>
  const c = q.data
  const can = (a: string) => c.allowed_actions.includes(a)
  const blockedActivate = c.status === 'Draft' ? c.blocked.activate : undefined      // DR-41: campus already runs a cycle this year
  return (
    <div className="space-y-5">
      <PageHeader title={`${c.cycle_name} · ${c.org_code}`} badge={<StatusBadge entity="Appraisal Cycle" status={c.status} />}
        back="/config/cycle" meta={[c.cycle_code, c.org_name, `${fmt(c.start_date)} – ${fmt(c.end_date)}`, c.cloned_from && `Clone từ ${c.cloned_from}`,
          c.updated && `Cập nhật lần cuối ${stampText(c.updated)}`]}
        actions={<>
          {can('activate') && <Button onClick={() => activate(c.id, `${c.cycle_code} ${c.org_code}`)}><Play className="size-4" />Kích hoạt</Button>}
          {blockedActivate && <Button disabled aria-describedby="activate-blocked"><Play className="size-4" />Kích hoạt</Button>}
          <RowActions label={`${c.cycle_code} ${c.org_code}`} actions={[
            ...(can('edit') ? [{ key: 'edit', label: 'Sửa', onClick: () => setDrawer({ mode: 'edit', cycle: c }) }] : []),
            ...(can('clone') ? [{ key: 'clone', label: 'Clone', onClick: () => setDrawer({ mode: 'clone', from: c.id, year: c.appraisal_year + 1 }) }] : []),
            ...(can('close') ? [{ key: 'lock', label: 'Đóng chu kỳ', onClick: () => setClosing(true) }] : []),
          ]} />
        </>} />
      <ConfirmBox open={closing} title={`Đóng chu kỳ ${c.cycle_code} ${c.org_code}?`} confirm="Đóng chu kỳ" onClose={() => setClosing(false)}
        text="Campus của chu kỳ đã publish. Đóng xong thì chu kỳ chỉ còn để xem (PM-41)."
        onConfirm={async () => {
          const { error } = await closeCycle(c.id)
          if (error) { toast.error(errorText(error)); return }
          await qc.invalidateQueries({ queryKey: ['cycle', c.id] })
          toast.success(`Đã đóng chu kỳ ${c.cycle_code} ${c.org_code}`)
          setClosing(false)
        }} />
      {blockedActivate && <p id="activate-blocked" className="text-sm text-muted-foreground">Chưa kích hoạt được: {blockedActivate}.</p>}
      {refused && <p role="alert" className="text-sm text-destructive">{refused}</p>}
      {c.warnings.map((w) => (
        <div key={w} role="status" className={`flex items-start gap-2 rounded-lg px-3 py-2 text-sm ${TONE_CLASS.warning}`}><TriangleAlert aria-hidden className="mt-0.5 size-4 shrink-0" />{w}</div>
      ))}
      <Tabs defaultValue="dates">
        <TabsList>
          <TabsTrigger value="info">Thông tin</TabsTrigger>
          <TabsTrigger value="dates">Mốc thời gian</TabsTrigger>
          <TabsTrigger value="policy">Policy đã chốt</TabsTrigger>
          <TabsTrigger value="history">History</TabsTrigger>
        </TabsList>
        <TabsContent value="info" className="pt-3"><Card><CardContent><InfoTab c={c} /></CardContent></Card></TabsContent>
        <TabsContent value="dates" className="pt-3">
          <Card><CardContent><CycleTimeline c={c} today={me?.today ?? ''} /></CardContent></Card>
        </TabsContent>
        <TabsContent value="policy" className="pt-3"><Card><CardContent><PolicyTab c={c} /></CardContent></Card></TabsContent>
        <TabsContent value="history" className="pt-3"><HistoryTab id={c.id} /></TabsContent>
      </Tabs>
      <CycleDrawer open={drawer} onClose={() => setDrawer(null)} />
    </div>
  )
}
