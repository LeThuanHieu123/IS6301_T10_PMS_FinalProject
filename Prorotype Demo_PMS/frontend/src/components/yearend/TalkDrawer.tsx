import { useState } from 'react'
import { Lock, Send } from 'lucide-react'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import type { MidYear } from '@/data/midyear'
import { addTalk, talkOf, type YearEnd } from '@/data/yearend'
import { flatKpis } from '@/lib/review'
import { fmtAt } from '@/lib/stamps'
import CountBadge from '@/components/ds/CountBadge'
import CountedTextarea from '@/components/ds/CountedTextarea'
import EmptyState from '@/components/ds/EmptyState'
import { Button } from '@/components/ui/button'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from '@/components/ui/sheet'

type Props = { b: MidYear; open: boolean; onClose: () => void; onDone: (b: MidYear) => void }

const ALL = 'all'
const GENERAL = 'general'

/** Drawer "Trao đổi với HR" (BR-37.2, PM-22, VIS-6; brief INC-07 "INC-7b"): the internal talk between the person rating and
 *  Campus HR / Corporate HR, oldest first, filtered to the whole goal sheet or one KPI. The box writes on the KPI being filtered,
 *  or on the whole goal sheet. The employee never sees it; talking never reopens the rating (BR-37.3). Who may write and why
 *  not comes from the backend (allowed_actions / blocked `talk_hr`). */
export default function TalkDrawer({ b, open, onClose, onDone }: Props) {
  const [filter, setFilter] = useState(ALL)
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const rows = talkOf(b) ?? []
  const kpi = filter !== ALL && filter !== GENERAL ? filter : null
  const shown = filter === ALL ? rows : rows.filter((t) => (filter === GENERAL ? t.kpi_code === null : t.kpi_code === filter))
  const can = b.allowed_actions.includes('talk_hr')
  const send = async () => {
    setBusy(true)
    const { data, error } = await addTalk(b.goal_sheet_id, text, kpi)
    setBusy(false)
    if (error) { toast.error(errorText(error)); return }
    setText('')
    onDone(data as YearEnd)
    toast.success('Đã gửi trao đổi')
  }
  return (
    <Sheet open={open} onOpenChange={(o) => !o && onClose()}>
      <SheetContent side="right" className="w-full gap-0 p-0 data-[side=right]:w-full data-[side=right]:sm:max-w-3xl">
        <SheetHeader className="space-y-3 border-b px-8 py-5 pr-14">
          <SheetTitle className="flex items-center gap-2 text-lg font-semibold">Trao đổi với HR<CountBadge n={rows.length} /></SheetTitle>
          <SheetDescription>Trao đổi nội bộ giữa L1 và Campus HR / Corporate HR. Nhân viên không thấy phần này.</SheetDescription>
          <Select value={filter} onValueChange={setFilter}>
            <SelectTrigger className="w-full" aria-label="Lọc trao đổi"><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>Tất cả ({rows.length})</SelectItem>
              <SelectItem value={GENERAL}>Cả goal sheet ({rows.filter((t) => t.kpi_code === null).length})</SelectItem>
              {flatKpis(b).map(({ kpi: k }) => (
                <SelectItem key={k.kpi_code} value={k.kpi_code}>{k.kpi_code} · {k.kpi_name} ({rows.filter((t) => t.kpi_code === k.kpi_code).length})</SelectItem>
              ))}
            </SelectContent>
          </Select>
        </SheetHeader>
        <div className="flex-1 space-y-3 overflow-y-auto px-8 py-5">
          {shown.length === 0 && <EmptyState icon={Lock} title="Chưa có trao đổi" text="L1 và HR trao đổi ở đây trước khi công bố kết quả." />}
          {shown.map((t) => (
            <article key={t.id} className="space-y-1 rounded-lg border px-4 py-3">
              <div className="flex flex-wrap items-center gap-x-2 gap-y-1 text-sm">
                <span className="font-medium">{t.author}</span>
                <span className="text-muted-foreground">{t.role}{t.acting_for ? ` · làm thay cho ${t.acting_for}` : ''}</span>
                <span className="inline-flex h-6 items-center rounded-full bg-muted px-2.5 font-mono text-xs">{t.kpi_code ?? 'Chung'}</span>
                <span className="ml-auto text-xs text-muted-foreground tabular-nums">{t.at ? fmtAt(t.at) : '—'}</span>
              </div>
              <p className="text-sm whitespace-pre-wrap">{t.content}</p>
            </article>
          ))}
        </div>
        <div className="space-y-2 border-t px-8 py-4">
          {can ? <>
            <CountedTextarea max={1000} value={text} onChange={(e) => setText(e.target.value)} rows={3}
              aria-label="Nội dung trao đổi" placeholder={kpi ? `Trao đổi về ${kpi}` : 'Trao đổi về cả goal sheet'} />
            <div className="flex justify-end">
              <Button type="button" disabled={busy || !text.trim()} onClick={send}><Send className="size-4" />Gửi</Button>
            </div>
          </> : <p className="text-sm text-muted-foreground">{b.blocked['talk_hr'] ?? 'Bạn chỉ xem trao đổi này.'}</p>}
        </div>
      </SheetContent>
    </Sheet>
  )
}
