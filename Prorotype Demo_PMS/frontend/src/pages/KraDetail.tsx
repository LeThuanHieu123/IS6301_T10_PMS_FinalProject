import { useState } from 'react'
import { useParams } from 'react-router'
import { Play, Power } from 'lucide-react'
import { errorText } from '@/data/api'
import { useKpis, useKras } from '@/data/library'
import { useKpiStatus, useKraStatus } from '@/data/useKpiStatus'
import { stampText } from '@/lib/stamps'
import KpiCards from '@/components/library/KpiCards'
import KpiDrawer, { type KpiDrawerOpen } from '@/components/library/KpiDrawer'
import KraDrawer from '@/components/library/KraDrawer'
import FieldList from '@/components/ds/FieldList'
import RichText from '@/components/ds/RichText'
import RowActions from '@/components/ds/RowActions'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import CountBadge from '@/components/ds/CountBadge'

/** Menu 2.1, one KRA (CR-015 mục 5, layout T like the KPI page): ←, name, status, the status button (Kích hoạt /
 *  Hủy kích hoạt, off with its reason, decision 0014 B2) and ⋮ Sửa; tabs Thông tin (mô tả, người / thời gian tạo,
 *  cập nhật) and KPI (the cards of 2.1). Read from the 2.1 lists: no extra call. */
export default function KraDetail() {
  const { code = '' } = useParams()
  const kras = useKras()
  const kpis = useKpis()
  const setKra = useKraStatus()
  const setKpi = useKpiStatus()
  const [edit, setEdit] = useState(false)
  const [kpiDrawer, setKpiDrawer] = useState<KpiDrawerOpen>(null)
  if (kras.isLoading || kpis.isLoading) return <Skeleton className="h-96 w-full" />
  const k = kras.data?.rows.find((r) => r.kra_code === code)
  if (kras.isError || kpis.isError || !k) return <p className="text-sm text-destructive">Không mở được KRA {code}{kras.error ? `: ${errorText(kras.error)}` : ''}</p>
  const mine = (kpis.data?.rows ?? []).filter((p) => p.kra_code === code)
  const can = (a: string) => k.allowed_actions.includes(a)
  const to = k.status === 'Active' ? 'inactivate' : 'activate'
  return (
    <div className="space-y-5">
      <PageHeader title={k.kra_name} badge={<StatusBadge entity="KRA" status={k.status} />} back="/library/kpi"
        meta={[k.kra_code, `${mine.length} KPI`, k.updated && `Cập nhật lần cuối ${stampText(k.updated)}`]}
        actions={<>
          {(can(to) || k.blocked[to]) && (
            <Button variant={to === 'activate' ? 'default' : 'outline'} disabled={!can(to)} title={k.blocked[to]} onClick={() => setKra(k.kra_code, to)}>
              {to === 'activate' ? <Play className="size-4" /> : <Power className="size-4" />}{to === 'activate' ? 'Kích hoạt' : 'Hủy kích hoạt'}
            </Button>
          )}
          <RowActions label={k.kra_code} actions={can('edit') ? [{ key: 'edit', label: 'Sửa', onClick: () => setEdit(true) }] : []} />
        </>} />
      {!can(to) && k.blocked[to] && <p className="text-sm text-muted-foreground">{k.blocked[to]}</p>}
      <Tabs defaultValue="info">
        <TabsList>
          <TabsTrigger value="info">Thông tin</TabsTrigger>
          <TabsTrigger value="kpis">KPI<CountBadge n={mine.length} /></TabsTrigger>
        </TabsList>
        <TabsContent value="info" className="pt-3">
          <Card><CardContent>
            <FieldList rows={[
              ['Mã KRA', <span className="font-mono">{k.kra_code}</span>], ['Tên KRA', k.kra_name],
              ['Mô tả', <RichText value={k.description} />],
              ['Status', <StatusBadge entity="KRA" status={k.status} />],
              ['Trọng số, rubric', 'Không có trong library; nhập khi đưa KRA vào template (BR-03.1)'],
              ['Tạo', stampText(k.created)], ['Cập nhật lần cuối', stampText(k.updated)],
            ]} />
          </CardContent></Card>
        </TabsContent>
        <TabsContent value="kpis" className="pt-3">
          <KpiCards kpis={mine} canCreate={!!kpis.data?.can_create && k.addable} onNew={() => setKpiDrawer({ mode: 'new', kra: k.kra_code })}
            onEdit={(p) => setKpiDrawer({ mode: 'edit', code: p.kpi_code })} onStatus={(p, x) => setKpi(p.kpi_code, x)} />
        </TabsContent>
      </Tabs>
      <KraDrawer open={edit ? k : null} onClose={() => setEdit(false)} />
      <KpiDrawer open={kpiDrawer} onClose={() => setKpiDrawer(null)} />
    </div>
  )
}
