import { useState } from 'react'
import { Link, useParams } from 'react-router'
import { Play, Power } from 'lucide-react'
import { errorText } from '@/data/api'
import { type Kpi, useKpi } from '@/data/library'
import { useKpiStatus } from '@/data/useKpiStatus'
import { FOCUS_RING } from '@/lib/focus'
import { stampText } from '@/lib/stamps'
import KpiDrawer, { type KpiDrawerOpen } from '@/components/library/KpiDrawer'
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
import CountBadge from '@/components/ds/CountBadge'

type TemplateRef = Kpi['templates'][number]
const LABEL = { activate: 'Kích hoạt', inactivate: 'Hủy kích hoạt' } as const

/** Menu 2.1, one KPI (layout T): ← (CR-015 mục 5), header with the status button (Kích hoạt / Hủy kích hoạt) and ⋮ (Sửa → drawer);
 *  tabs Thông tin and the templates that hold the KPI. A blocked status button stays visible, off, with the reason. */
export default function KpiDetail() {
  const { code = '' } = useParams()
  const q = useKpi(code)
  const setStatus = useKpiStatus()
  const [drawer, setDrawer] = useState<KpiDrawerOpen>(null)
  if (q.isLoading) return <Skeleton className="h-96 w-full" />
  if (q.isError || !q.data) return <p className="text-sm text-destructive">Không mở được KPI {code}: {errorText(q.error)}</p>
  const k = q.data
  const can = (a: string) => k.allowed_actions.includes(a)
  // only the button that fits the status: Kích hoạt for Draft / Inactive, Hủy kích hoạt for Active (off with the reason)
  const fits = (a: string) => (a === 'inactivate' ? k.status === 'Active' : k.status !== 'Active')
  const statusButton = (a: 'activate' | 'inactivate') => fits(a) && (can(a) || k.blocked[a]) && (
    <Button key={a} variant={a === 'activate' ? 'default' : 'outline'} disabled={!can(a)} title={k.blocked[a]} onClick={() => setStatus(k.kpi_code, a)}>
      {a === 'activate' ? <Play className="size-4" /> : <Power className="size-4" />}{LABEL[a]}
    </Button>
  )
  const blockedNote = Object.entries(k.blocked).filter(([a]) => fits(a)).map(([a, why]) => `${LABEL[a as keyof typeof LABEL] ?? a}: ${why}`)
  return (
    <div className="space-y-5">
      <PageHeader title={k.kpi_name} badge={<StatusBadge entity="KPI" status={k.status} />}
        back="/library/kpi" meta={[k.kpi_code, <Link className={`rounded-sm text-primary hover:underline ${FOCUS_RING}`} to={`/library/kra/${k.kra_code}`}>{k.kra_code} {k.kra_name}</Link>,
          k.updated && `Cập nhật lần cuối ${stampText(k.updated)}`]}
        actions={<>
          {statusButton('activate')}{statusButton('inactivate')}
          <RowActions label={k.kpi_code} actions={can('edit') ? [{ key: 'edit', label: 'Sửa', onClick: () => setDrawer({ mode: 'edit', code: k.kpi_code }) }] : []} />
        </>} />
      {blockedNote.length > 0 && <p className="text-sm text-muted-foreground">{blockedNote.join(' · ')}</p>}
      <Tabs defaultValue="info">
        <TabsList>
          <TabsTrigger value="info">Thông tin</TabsTrigger>
          <TabsTrigger value="templates">Template dùng KPI<CountBadge n={k.templates.length} /></TabsTrigger>
        </TabsList>
        <TabsContent value="info" className="pt-3">
          <Card><CardContent>
            <FieldList rows={[
              ['Mã KPI', <span className="font-mono">{k.kpi_code}</span>], ['KRA', `${k.kra_code} ${k.kra_name}`], ['Mô tả', <RichText value={k.description} />],
              ['Đơn vị', k.unit], ['Cách đo', k.progress_type], ['Chiều tốt', k.direction === 'Lower' ? 'Lower (càng thấp càng tốt)' : 'Higher (càng cao càng tốt)'],
              ['Cộng dồn trong năm', k.cumulative], ['Target (cả năm)', k.target === null ? null : `${k.target}${k.unit ? ` ${k.unit}` : ''}`],
              ['Auto Rating', k.achievement_input], ['Nguồn dữ liệu', k.data_source],
              ['Khóa', Object.values(k.locked_fields)[0]],
              ['Tạo', stampText(k.created)], ['Cập nhật lần cuối', stampText(k.updated)],
            ]} />
          </CardContent></Card>
        </TabsContent>
        <TabsContent value="templates" className="pt-3">
          <ListPanel>
            {k.templates.length === 0
              ? <p className="px-4 py-6 text-sm text-muted-foreground">KPI chưa nằm trong template nào.</p>
              : <DataTable<TemplateRef> label="Template dùng KPI" rows={k.templates} paged={false} rowKey={(t) => t.template_code} columns={[
                  { key: 'name', header: 'Template', cell: (t) => (
                    <><Link className={`rounded-sm font-medium text-primary hover:underline ${FOCUS_RING}`} to={`/library/templates/${t.template_code}`}>{t.template_name}</Link>
                      <div className="mt-0.5 font-mono text-xs text-muted-foreground">{t.template_code}</div></>) },
                  { key: 'version', header: 'Version', width: '8rem', align: 'center', cell: (t) => <span className="tabular-nums">{t.version == null ? '—' : `v${t.version}`}</span> },
                  { key: 'status', header: 'Status', width: '10rem', cell: (t) => <StatusBadge entity="Template" status={t.status} /> },
                ]} />}
          </ListPanel>
        </TabsContent>
      </Tabs>
      <KpiDrawer open={drawer} onClose={() => setDrawer(null)} />
    </div>
  )
}
