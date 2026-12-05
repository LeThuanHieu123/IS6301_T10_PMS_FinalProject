import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router'
import { useQueryClient } from '@tanstack/react-query'
import { CalendarClock, Send, Settings } from 'lucide-react'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { type Member, type Preview, publishPool, useBoard, usePools } from '@/data/normalization'
import { shareText } from '@/lib/norm'
import BellCurve from '@/components/norm/BellCurve'
import HistoryTable from '@/components/norm/HistoryTable'
import LevelCards from '@/components/norm/LevelCards'
import LevelDrawer, { type LevelOpen } from '@/components/norm/LevelDrawer'
import MemberTable from '@/components/norm/MemberTable'
import PoolStats from '@/components/norm/PoolStats'
import SettingsDrawer from '@/components/norm/SettingsDrawer'
import ConfirmBox from '@/components/ds/ConfirmBox'
import EmptyState from '@/components/ds/EmptyState'
import HeaderSelect from '@/components/ds/HeaderSelect'
import NoticeBanner from '@/components/NoticeBanner'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

const YEARS = [{ code: '2026', name: 'Năm 2026' }, { code: '2025', name: 'Năm 2025' }]
const OPEN = ['Normalization', 'Published', 'Closed']

/** Menu 4 Normalization (Corporate HR only; brief INC-08 "INC-8" màn hình 1; sample UI used for the layout only): year and
 *  pool (campus) at the top right, Settings and Publish; tab Calibration Board (number cards, bell curve, 10 level cards,
 *  warning bar, people table with ↑ ↓) and tab Lịch sử chuẩn hóa. Everything shown comes from the backend. */
export default function Normalization() {
  const qc = useQueryClient()
  const navigate = useNavigate()
  const [year, setYear] = useState('2026')
  const pools = usePools(Number(year))
  const [org, setOrg] = useState('')
  const pool = pools.data?.find((p) => p.org_code === org) ?? pools.data?.[0]
  useEffect(() => { if (pools.data?.length && !pools.data.some((p) => p.org_code === org)) setOrg(pools.data[0].org_code) }, [pools.data, org])
  const open = !!pool && OPEN.includes(pool.cycle_status)
  const board = useBoard(open ? pool?.cycle_id : undefined)
  const [level, setLevel] = useState('')
  const [drawer, setDrawer] = useState<LevelOpen>(null)
  const [preview, setPreview] = useState<Preview | null>(null)
  const [settings, setSettings] = useState(false)
  const [confirm, setConfirm] = useState(false)
  const b = board.data
  const rows = preview?.distribution ?? b?.distribution ?? []
  const warns = rows.filter((r) => r.warn || r.post_warn)
  const doPublish = async () => {
    const { error } = await publishPool(b!.cycle_id, b!.revision)
    if (error) { toast.error(errorText(error)); await qc.invalidateQueries({ queryKey: ['board'] }); return }
    await Promise.all(['board', 'pools', 'norm-records'].map((k) => qc.invalidateQueries({ queryKey: [k] })))
    toast.success(`Đã publish pool ${b!.org_code} (${b!.people} người)`)
    setConfirm(false)
  }
  const canPublish = !!b?.allowed_actions.includes('publish')
  return (
    <div className="space-y-5">
      <PageHeader title="Normalization" badge={pool && <StatusBadge entity="Appraisal Cycle" status={pool.cycle_status} />}
        meta={pool ? [`${pool.org_name} (${pool.org_code})`, pool.cycle_code] : undefined}
        description="Calibration Board: chuẩn hóa điểm Year-End theo pool (campus) rồi publish kết quả."
        actions={<>
          <HeaderSelect label="Năm đánh giá" options={YEARS} value={year} onChange={setYear} />
          {pools.data && <HeaderSelect label="Pool" options={pools.data.map((p) => ({ code: p.org_code, name: `Pool ${p.org_code}` }))}
            value={pool?.org_code ?? ''} onChange={setOrg} />}
          <Button variant="outline" onClick={() => setSettings(true)}><Settings className="size-4" />Settings</Button>
          {b && b.cycle_status === 'Normalization' && (
            <Button disabled={!canPublish} title={b.publish_block?.message} onClick={() => setConfirm(true)}><Send className="size-4" />Publish</Button>)}
        </>} />
      {pools.isLoading && <Skeleton className="h-40 w-full" />}
      {pools.isError && <p className="text-sm text-destructive">Không tải được danh sách pool: {errorText(pools.error)}</p>}
      {pool && !open && <EmptyState icon={CalendarClock} title="Pool chưa mở chuẩn hóa"
        text={`Chu kỳ ${pool.cycle_code} của ${pool.org_code} đang ở ${pool.cycle_status}; board mở khi chu kỳ sang giai đoạn chuẩn hóa (01/12).`} />}
      {board.isLoading && open && <Skeleton className="h-96 w-full" />}
      {board.isError && <p className="text-sm text-destructive">Không tải được board: {errorText(board.error)}</p>}
      {b && (
        <Tabs defaultValue="board">
          <TabsList><TabsTrigger value="board">Calibration Board</TabsTrigger><TabsTrigger value="history">Lịch sử chuẩn hóa</TabsTrigger></TabsList>
          <TabsContent value="board" className="space-y-5 pt-2">
            {b.publish_block && b.cycle_status === 'Normalization' && (
              <NoticeBanner tone="info" title="Chưa publish được">
                <p>{b.publish_block.message}: {b.publish_block.emp_codes.join(', ')}</p>
              </NoticeBanner>)}
            <PoolStats b={b} />
            <BellCurve rows={rows} preview={!!preview} />
            <LevelCards rows={rows} value={level} onChange={setLevel} />
            {warns.length > 0 && (
              <NoticeBanner tone="warning" title={`${warns.length} mức lệch guideline (chỉ cảnh báo, không chặn publish)`}>
                {warns.map((r) => <p key={r.level_code}>{r.level_code}: trước {r.count} người ({shareText(r.share)}), sau {r.post_count} người ({shareText(r.post_share)}); chuẩn {shareText(r.standard_share)} ± {shareText(r.tolerance)} ({Number(r.expected).toFixed(1)} người)</p>)}
              </NoticeBanner>)}
            <MemberTable b={b} level={level} onPool={() => setDrawer({ kind: 'pool' })}
              onPerson={(m: Member, code) => setDrawer({ kind: 'person', member: m, preset: code })}
              onOpen={(m) => navigate(`/goal-setting/${m.goal_sheet_id}?tab=year-end`)} />
          </TabsContent>
          <TabsContent value="history" className="pt-2"><HistoryTable cycleId={b.cycle_id} /></TabsContent>
        </Tabs>
      )}
      {b && <LevelDrawer b={b} open={drawer} onClose={() => setDrawer(null)} onPreview={setPreview} />}
      <SettingsDrawer open={settings} onClose={() => setSettings(false)} />
      {b && <ConfirmBox open={confirm} title={`Publish pool ${b.org_code}?`} confirm="Publish" onClose={() => setConfirm(false)}
        text={`Nhân viên sẽ thấy final rating của ${b.people} người; sau publish không chuẩn hóa lại được.`} onConfirm={doPublish} />}
    </div>
  )
}
