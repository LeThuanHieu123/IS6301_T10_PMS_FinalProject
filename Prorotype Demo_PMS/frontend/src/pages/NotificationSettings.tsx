import { useMemo, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { SearchX } from 'lucide-react'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { type NotificationSetting, saveNotificationSetting, useNotificationSettings } from '@/data/notificationSettings'
import { fold } from '@/lib/format'
import NotificationDrawer, { showOffsets } from '@/components/config/NotificationDrawer'
import ChipList from '@/components/ds/ChipList'
import EmptyState from '@/components/ds/EmptyState'
import DataTable, { type Column } from '@/components/ds/DataTable'
import { stampColumns } from '@/components/ds/Stamps'
import { useStampFilter } from '@/lib/useStampFilter'
import FilterBar, { type FilterField } from '@/components/ds/FilterBar'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import RowActions from '@/components/ds/RowActions'
import SearchBox from '@/components/ds/SearchBox'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Skeleton } from '@/components/ui/skeleton'
import { Switch } from '@/components/ui/switch'

const ALL = { value: '', label: 'Tất cả' }
const GROUPS = [ALL, { value: 'event', label: 'Theo sự kiện' }, { value: 'reminder', label: 'Nhắc hạn' }]
const STATE = [ALL, { value: 'on', label: 'Đang bật' }, { value: 'off', label: 'Đang tắt' }]

/** Menu 8.4 Notification (PM-38): the 23 types of docs/design/05 (DR-33, v29). A type switched off sends nothing. No real
 *  e-mail: every notification goes to the bell of each person (BR-32.1). Every role reads the list (v21, CR-024);
 *  only Corporate HR (can_edit) gets the switch and Sửa, the others get Xem chi tiết (the drawer, read only). */
export default function NotificationSettings() {
  const list = useNotificationSettings()
  const qc = useQueryClient()
  const [q, setQ] = useState('')
  const [group, setGroup] = useState('')
  const [stage, setStage] = useState('')
  const [state, setState] = useState('')
  const [open, setOpen] = useState<NotificationSetting | null>(null)
  const all = useMemo(() => list.data?.rows ?? [], [list.data])
  const canEdit = !!list.data?.can_edit
  const stamp = useStampFilter(all, ['updated'])            // a fixed list of events: nobody creates them (CR-015 mục 3)
  const fields: FilterField[] = [
    { key: 'group', label: 'Nhóm', value: group, onChange: setGroup, options: GROUPS },
    { key: 'stage', label: 'Giai đoạn', value: stage, onChange: setStage, options: [ALL, ...[...new Set(all.map((r) => r.stage))].map((s) => ({ value: s, label: s }))] },
    { key: 'state', label: 'Bật / tắt', value: state, onChange: setState, options: STATE },
    ...stamp.fields,
  ]
  const rows = useMemo(() => {
    const s = fold(q.trim())
    return all.filter((r) => (!s || fold(`${r.event_code} ${r.title} ${r.when}`).includes(s)) && (!group || r.group === group)
      && (!stage || r.stage === stage) && (!state || r.enabled === (state === 'on')) && stamp.match(r))
  }, [all, q, group, stage, state, stamp.key]) // eslint-disable-line react-hooks/exhaustive-deps
  const flip = async (r: NotificationSetting, on: boolean) => {
    const { error } = await saveNotificationSetting(r.event_code, { enabled: on, template: r.template, offset_days: r.offset_days })
    if (error) toast.error(errorText(error))
    else toast.success(`${r.title}: ${on ? 'đã bật' : 'đã tắt, hệ thống không gửi loại này'}`)
    qc.invalidateQueries({ queryKey: ['notification-settings'] })
  }
  const columns: Column<NotificationSetting>[] = [
    { key: 'title', header: 'Loại thông báo', cell: (r) => <><div className="font-medium">{r.title}</div><div className="mt-0.5 font-mono text-xs text-muted-foreground">{r.event_code}</div></> },
    { key: 'when', header: 'Khi nào gửi', width: '11rem', wrap: true, cell: (r) => r.when },
    { key: 'to', header: 'Người nhận', width: '9rem', cell: (r) => <ChipList items={r.recipients} /> },
    { key: 'offsets', header: 'Lịch nhắc', width: '7rem', cell: (r) => (r.group === 'reminder' ? <span className="tabular-nums">{showOffsets(r.offset_days)}</span> : <span className="text-muted-foreground">Gửi ngay</span>) },
    ...stampColumns<NotificationSetting>(undefined, ['updated']),
    { key: 'status', header: 'Status', width: '7.5rem', cell: (r) => <StatusBadge status={r.enabled ? 'Đang bật' : 'Đang tắt'} /> },
  ]
  // "Thao tác" (CR-016 mục 1): Corporate HR gets the Bật / Tắt switch, then ⋮ with Sửa; the other roles ⋮ with Xem chi tiết
  const actions = (r: NotificationSetting) => (
    <div className="flex items-center justify-center gap-2">
      {canEdit && <Switch checked={r.enabled} onCheckedChange={(on) => flip(r, on)} aria-label={`Bật / tắt ${r.title}`} />}
      <RowActions label={r.title} actions={[canEdit ? { key: 'edit', label: 'Sửa', onClick: () => setOpen(r) } : { key: 'view', label: 'Xem chi tiết', onClick: () => setOpen(r) }]} />
    </div>
  )
  return (
    <div className="space-y-5">
      <PageHeader title="Notification" count={list.isSuccess ? `${rows.length} loại` : undefined}
        description={`Thông báo vào chuông của từng tài khoản, không gửi email. Người nhận theo business rule.${list.isSuccess && !canEdit ? ' Chỉ Corporate HR bật / tắt và sửa; bạn chỉ xem.' : ''}`} />
      <ListPanel toolbar={<FilterBar fields={fields} onReset={() => { setGroup(''); setStage(''); setState(''); stamp.reset() }}
        search={<SearchBox value={q} onChange={setQ} label="Tìm loại thông báo" placeholder="Tìm tên, mã hoặc khi nào gửi…" />} />}>
        {list.isError && <PanelNote><p className="text-sm text-destructive">Không tải được cấu hình thông báo: {errorText(list.error)}</p></PanelNote>}
        {list.isLoading && <PanelNote><div className="space-y-2">{[0, 1, 2, 3, 4].map((i) => <Skeleton key={i} className="h-12 w-full" />)}</div></PanelNote>}
        {list.isSuccess && (rows.length === 0
          ? <EmptyState bare icon={SearchX} title="Không có loại thông báo nào khớp" text="Thử bỏ bớt bộ lọc hoặc đổi từ khóa tìm." />
          : <DataTable label="Danh sách loại thông báo" rows={rows} columns={columns} rowKey={(r) => r.event_code} resetKey={`${q}|${group}|${stage}|${state}|${stamp.key}`}
              onOpen={setOpen} actions={actions} />)}
      </ListPanel>
      <NotificationDrawer row={open} readOnly={!canEdit} onClose={() => setOpen(null)} />
    </div>
  )
}
