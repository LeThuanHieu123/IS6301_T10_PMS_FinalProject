import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router'
import { CalendarClock, Send, TriangleAlert } from 'lucide-react'
import { errorText } from '@/data/api'
import { type Preview, useBoard, usePoolCycles, usePools } from '@/data/normalization'
import BoardTab, { offRows } from '@/components/norm/BoardTab'
import HistoryTable from '@/components/norm/HistoryTable'
import LevelDrawer, { type LevelOpen } from '@/components/norm/LevelDrawer'
import PublishDialog from '@/components/norm/PublishDialog'
import SettingsDrawer from '@/components/norm/SettingsDrawer'
import SettingsView from '@/components/norm/SettingsView'
import CountBadge from '@/components/ds/CountBadge'
import CycleSelect from '@/components/ds/CycleSelect'
import EmptyState from '@/components/ds/EmptyState'
import HeaderSelect from '@/components/ds/HeaderSelect'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

const OPEN = ['Normalization', 'Published', 'Closed']

/** Menu 4 Normalization (Corporate HR only; brief INC-08 "INC-8" màn hình 1; CR-033, decision 0035 B5, B7, B8, B10; CR-034,
 *  decision 0036 B2 - B4; sample UI used for the layout only). Top right, like menu 3: "Campus" (C01 · name) then "Chu kỳ"
 *  (cycle name), then Publish (opens its confirm box while the cycle of the campus is in Normalization, `open_publish`).
 *  Tabs: "Bảng chuẩn hóa" (an amber chip with a warning sign, no number, while a level is off the guideline on Final and
 *  the campus is not published: backend `alert`; pressing the tab opens the warning bar again), "Cài đặt chuẩn hóa" (of
 *  the cycle shown: read only + Sửa, or the snapshot kept at publish, read only, BR-27.3; works even before the campus
 *  opens normalization), "Lịch sử chuẩn hóa". Everything shown comes from the backend; the words say "campus" (the
 *  internal docs keep "pool") and "nhân viên". */
export default function Normalization() {
  const navigate = useNavigate()
  const cycles = usePoolCycles()
  const [cycleCode, setCycleCode] = useState('')
  const cycle = cycles.data?.find((c) => c.code === cycleCode) ?? cycles.data?.[0]
  const pools = usePools(cycle?.year)
  const [org, setOrg] = useState('')
  const pool = pools.data?.find((p) => p.org_code === org) ?? pools.data?.[0]
  useEffect(() => { if (pools.data?.length && !pools.data.some((p) => p.org_code === org)) setOrg(pools.data[0].org_code) }, [pools.data, org])
  const open = !!pool && OPEN.includes(pool.cycle_status)
  const board = useBoard(open ? pool?.cycle_id : undefined)
  const [tab, setTab] = useState('board')
  const [warnOpen, setWarnOpen] = useState(true)
  const [applied, setApplied] = useState('')
  const [drawer, setDrawer] = useState<LevelOpen>(null)
  const [preview, setPreview] = useState<Preview | null>(null)
  const [settings, setSettings] = useState(false)
  const [publish, setPublish] = useState(false)
  const b = board.data
  useEffect(() => { setWarnOpen(true) }, [pool?.cycle_id])                           // another campus: the bar shows again
  useEffect(() => { setApplied('') }, [pool?.cycle_id, b?.cycle_status])             // after publish nobody is "Chưa áp mức"
  const rows = preview?.distribution ?? b?.distribution ?? []
  const warns = offRows(rows).length
  const showPending = () => {                                                         // "Xem trong bảng" of the confirm box
    setPublish(false); setTab('board'); setApplied('pending')
    window.setTimeout(() => document.getElementById('nl-members')?.scrollIntoView({ block: 'start' }), 50)
  }
  const notOpen = pool
    ? <EmptyState icon={CalendarClock} title="Campus chưa mở chuẩn hóa"
        text={`Chu kỳ ${pool.cycle_code} của campus ${pool.org_code} đang ở ${pool.cycle_status}; bảng chuẩn hóa mở khi chu kỳ sang giai đoạn chuẩn hóa (01/12).`} />
    : <EmptyState icon={CalendarClock} title="Chu kỳ chưa có campus nào" text="Chọn chu kỳ khác ở góc trên bên phải." />
  const boardBody = !open ? notOpen
    : board.isLoading ? <Skeleton className="h-96 w-full" />
      : board.isError ? <p className="text-sm text-destructive">Không tải được bảng chuẩn hóa: {errorText(board.error)}</p>
        : b && <BoardTab b={b} rows={rows} preview={!!preview} warnOpen={warnOpen} onWarnClose={() => setWarnOpen(false)}
            applied={applied} onApplied={setApplied} onPool={() => setDrawer({ kind: 'pool' })}
            onPerson={(m, code) => setDrawer({ kind: 'person', member: m, preset: code })}
            onOpen={(m) => navigate(`/goal-setting/${m.goal_sheet_id}?tab=year-end`)} />
  return (
    <div className="space-y-5">
      <PageHeader title="Normalization" badge={pool && <StatusBadge entity="Appraisal Cycle" status={pool.cycle_status} />}
        meta={pool ? [`${pool.org_name} (${pool.org_code})`, pool.cycle_code] : undefined}
        description="Bảng chuẩn hóa: chuẩn hóa điểm Year-End theo campus rồi publish kết quả."
        actions={<>
          {pools.data && <HeaderSelect label="Campus" options={pools.data.map((p) => ({ code: p.org_code, name: p.org_name }))}
            value={pool?.org_code ?? ''} onChange={setOrg} show={(o) => `${o.code} · ${o.name}`} />}
          {cycles.data && <CycleSelect cycles={cycles.data} value={cycle?.code} onChange={setCycleCode} />}
          {b?.allowed_actions.includes('open_publish') && <Button onClick={() => setPublish(true)}><Send className="size-4" />Publish</Button>}
        </>} />
      {(cycles.isLoading || pools.isLoading) && <Skeleton className="h-40 w-full" />}
      {(cycles.isError || pools.isError) && <p className="text-sm text-destructive">Không tải được danh sách campus: {errorText(cycles.error ?? pools.error)}</p>}
      {pools.data && (
        <Tabs value={tab} onValueChange={setTab}>
          <TabsList>
            <TabsTrigger value="board" onClick={() => setWarnOpen(true)}>
              Bảng chuẩn hóa
              {warns > 0 && <CountBadge icon={TriangleAlert} tone="waiting" label="Có mức lệch guideline" title="Có mức lệch guideline: bấm để xem" />}
            </TabsTrigger>
            <TabsTrigger value="settings">Cài đặt chuẩn hóa</TabsTrigger>
            <TabsTrigger value="history">Lịch sử chuẩn hóa</TabsTrigger>
          </TabsList>
          <TabsContent value="board" className="pt-2">{boardBody}</TabsContent>
          <TabsContent value="settings" className="pt-2"><SettingsView cycleId={pool?.cycle_id} onEdit={() => setSettings(true)} /></TabsContent>
          <TabsContent value="history" className="pt-2">{b ? <HistoryTable cycleId={b.cycle_id} /> : notOpen}</TabsContent>
        </Tabs>
      )}
      {b && <LevelDrawer b={b} open={drawer} onClose={() => setDrawer(null)} onPreview={setPreview} />}
      <SettingsDrawer cycleId={pool?.cycle_id} open={settings} onClose={() => setSettings(false)} />
      {b && <PublishDialog b={b} open={publish} onClose={() => setPublish(false)} onShowPending={showPending} />}
    </div>
  )
}
