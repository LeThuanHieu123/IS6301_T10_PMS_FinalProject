import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { deletePolicy, type Policy, usePolicy } from '@/data/policies'
import { fmt } from '@/lib/format'
import { FOCUS_RING } from '@/lib/focus'
import { stampText } from '@/lib/stamps'
import ConfirmDelete from '@/components/config/ConfirmDelete'
import PolicyDrawer, { type PolicyDrawerOpen } from '@/components/config/PolicyDrawer'
import PolicyHistory from '@/components/config/PolicyHistory'
import PolicySwitch from '@/components/config/PolicySwitch'
import DataTable from '@/components/ds/DataTable'
import FieldList from '@/components/ds/FieldList'
import ListPanel from '@/components/ds/ListPanel'
import RichText from '@/components/ds/RichText'
import RowActions from '@/components/ds/RowActions'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Card, CardContent } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import CountBadge from '@/components/ds/CountBadge'

function Info({ p }: { p: Policy }) {
  const lockNote = (f: string) => (p.locked_fields[f] ? <span className="text-xs text-muted-foreground"> ({p.locked_fields[f]})</span> : null)
  return (
    <FieldList rows={[
      ['Mã policy', <span className="font-mono">{p.policy_code}</span>],
      ['Mô tả', <RichText value={p.description} />],
      ['Năm đánh giá', <>{p.appraisal_year}{lockNote('appraisal_year')}</>],
      ['Campus áp dụng', p.campuses.join(', ')],
      ['Self : L1', <>{p.self_weight} : {p.l1_weight}{lockNote('self_weight')}</>],
      ['Gia hạn tối đa', <>{p.self_ext_max_days} ngày làm việc{lockNote('self_ext_max_days')}</>],
      ['Hạn chấm tối đa L1', <>{fmt(p.l1_late_last_date)}{lockNote('l1_late_last_date')}</>],
      ['Số ngày khóa', <>{p.goal_lock_days} ngày trước ngày mở Mid-Year{lockNote('goal_lock_days')}</>],
      ['Submit lại', <>{p.goal_resubmit_days} ngày sau khi được áp lại{lockNote('goal_resubmit_days')}</>],
      ['Clone từ', p.cloned_from],
      ['Version', `v${p.version} · ${p.change_reason}`],
      ['Tạo', stampText(p.created)],
      ['Cập nhật lần cuối', stampText(p.updated)],
    ]} />
  )
}

/** Menu 8.1, one policy (layout T): header with the Bật switch and ⋮ (Sửa, Clone → drawer; Xóa); tabs Thông tin,
 *  Chu kỳ đã chốt, History. */
export default function PolicyDetail() {
  const { code = '' } = useParams()
  const q = usePolicy(code)
  const qc = useQueryClient()
  const navigate = useNavigate()
  const [drawer, setDrawer] = useState<PolicyDrawerOpen>(null)
  const [confirm, setConfirm] = useState(false)
  if (q.isLoading) return <Skeleton className="h-96 w-full" />
  if (q.isError || !q.data) return <p className="text-sm text-destructive">Không mở được policy {code}: {errorText(q.error)}</p>
  const p = q.data
  const can = (a: string) => p.allowed_actions.includes(a)
  const refresh = () => ['policies', 'policy', 'policy-history', 'cycle'].forEach((k) => qc.invalidateQueries({ queryKey: [k] }))
  const remove = async () => {
    const { error } = await deletePolicy(p.policy_code)
    setConfirm(false)
    if (error) return toast.error(errorText(error))
    toast.success(`Đã xóa ${p.policy_code}`)
    refresh()
    navigate('/config/policy')
  }
  return (
    <div className="space-y-5">
      <PageHeader title={p.policy_name} badge={<StatusBadge entity="Appraisal Policy" status={p.status} />}
        back="/config/policy" meta={[p.policy_code, `Version ${p.version}`, `Năm ${p.appraisal_year}`, p.updated && `Cập nhật lần cuối ${stampText(p.updated)}`]}
        actions={<RowActions label={p.policy_code} actions={[
          ...(can('edit') ? [{ key: 'edit', label: 'Sửa', onClick: () => setDrawer({ mode: 'edit', policy: p }) }] : []),
          ...(can('clone') ? [{ key: 'clone', label: 'Clone', onClick: () => setDrawer({ mode: 'clone', from: p.policy_code }) }] : []),
          ...(can('delete') ? [{ key: 'delete', label: 'Xóa', tone: 'destructive' as const, onClick: () => setConfirm(true) }] : []),
        ]} />} />
      {[...p.allowed_actions, ...Object.keys(p.blocked)].some((a) => a.startsWith('toggle')) && <PolicySwitch policy={p} showReason />}
      <Tabs defaultValue="info">
        <TabsList>
          <TabsTrigger value="info">Thông tin</TabsTrigger>
          <TabsTrigger value="cycles">Chu kỳ đã chốt<CountBadge n={p.cycles.length} /></TabsTrigger>
          <TabsTrigger value="history">History</TabsTrigger>
        </TabsList>
        <TabsContent value="info" className="pt-3">
          <Card><CardContent><Info p={p} /></CardContent></Card>
        </TabsContent>
        <TabsContent value="cycles" className="pt-3">
          {p.cycles.length === 0
            ? <p className="text-sm text-muted-foreground">Chưa có chu kỳ nào chốt policy này. Chu kỳ chốt policy lúc Campus HR kích hoạt (BR-35.5).</p>
            : (
              <ListPanel>
                <DataTable<Policy['cycles'][number]> label="Chu kỳ đã chốt policy" rows={p.cycles} paged={false} rowKey={(c) => String(c.id)} columns={[
                  { key: 'cycle', header: 'Chu kỳ', cell: (c) => <Link className={`rounded-sm font-medium text-primary hover:underline ${FOCUS_RING}`} to={`/config/cycle/${c.id}`}>{c.cycle_code}</Link> },
                  { key: 'campus', header: 'Campus', width: '10rem', cell: (c) => c.org_code },
                  { key: 'status', header: 'Status', width: '10rem', cell: (c) => <StatusBadge entity="Appraisal Cycle" status={c.status} /> },
                ]} />
              </ListPanel>
            )}
        </TabsContent>
        <TabsContent value="history" className="pt-3"><PolicyHistory code={p.policy_code} /></TabsContent>
      </Tabs>
      <PolicyDrawer open={drawer} onClose={() => setDrawer(null)} />
      <ConfirmDelete open={confirm} onClose={() => setConfirm(false)} onConfirm={remove} confirm="Xóa policy" title={`Xóa ${p.policy_code}?`}
        text="Policy và toàn bộ History của nó bị xóa hẳn, không lấy lại được (BR-35.8)." />
    </div>
  )
}
