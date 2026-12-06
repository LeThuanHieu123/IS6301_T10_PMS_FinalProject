import { type ReactNode, useState } from 'react'
import { Lock, Pencil } from 'lucide-react'
import { errorText } from '@/data/api'
import { type NormSettings, useNormSettings } from '@/data/normalization'
import { fmt } from '@/lib/format'
import { fmtAt } from '@/lib/stamps'
import { pctText, shareText } from '@/lib/norm'
import CollapseFrame from '@/components/ds/CollapseFrame'
import DataTable, { type Column } from '@/components/ds/DataTable'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'

type Guide = NormSettings['guideline'][number]
type Level = NormSettings['levels'][number]

const guideCols: Column<Guide>[] = [
  { key: 'level', header: 'Mức', width: '5rem', cell: (g) => <span className="font-semibold">{g.level_code}</span> },
  { key: 'points', header: 'Điểm', width: '5rem', align: 'center', cell: (g) => g.points },
  { key: 'share', header: 'Tỷ lệ chuẩn', width: '8rem', align: 'center', cell: (g) => shareText(g.standard_share) },
  { key: 'tol', header: 'Mức lệch cho phép', width: '10rem', align: 'center', cell: (g) => `± ${shareText(g.tolerance)}` },
]
const levelCols: Column<Level>[] = [
  { key: 'code', header: 'Mã', width: '7rem', cell: (l) => l.level_code },
  { key: 'name', header: 'Tên mức', cell: (l) => l.name },
  { key: 'pct', header: 'Điều chỉnh', width: '7rem', align: 'center', cell: (l) => pctText(l.pct) },
]

/** "Vd 3A chuẩn 23% ± 5%: từ 18% đến 28% là đạt" from the guideline itself (decision 0036 B9). */
function example(g: Guide[]): string | null {
  const r = g.find((x) => x.level_code === '3A') ?? g[0]
  if (!r) return null
  const share = Number(r.standard_share), tol = Number(r.tolerance)
  return `Vd ${r.level_code} chuẩn ${shareText(r.standard_share)} ± ${shareText(r.tolerance)}: từ ${shareText(String(Math.max(0, share - tol)))} `
    + `đến ${shareText(String(Math.min(1, share + tol)))} là đạt.`
}

/** One framed block: a title, a line under it, the content. */
function Block({ title, note, children }: { title: string; note: string; children: ReactNode }) {
  return (
    <section aria-label={title} className="space-y-3 rounded-xl border bg-card p-5 shadow-xs">
      <div><h2 className="text-base font-semibold">{title}</h2><p className="text-sm text-muted-foreground">{note}</p></div>
      {children}
    </section>
  )
}

/** Tab "Cài đặt chuẩn hóa" of menu 4 (PM-36; BR-27.1, BR-25.2, BR-23.1, BR-27.3; CR-033 B7; CR-034, decision 0036 B4, B6, B9):
 *  the settings of the cycle shown, one block each: the guideline (standard share ± mức lệch cho phép of each level, with
 *  an example), the minimum people of a campus, the 7 levels (a frame closed at first: they are fixed). A cycle not
 *  published reads the settings in force and "Sửa" (backend `save_settings`) opens the drawer; a published one reads the
 *  snapshot kept at its publish, read only: "Sửa" is off with the reason. Works even before the campus opens normalization. */
export default function SettingsView({ cycleId, onEdit }: { cycleId: number | undefined; onEdit: () => void }) {
  const s = useNormSettings(cycleId)
  const [levelsOpen, setLevelsOpen] = useState(false)
  if (s.isLoading) return <Skeleton className="h-64 w-full" />
  if (s.isError || !s.data) return <p className="text-sm text-destructive">Không tải được cài đặt chuẩn hóa: {errorText(s.error)}</p>
  const d = s.data
  const kept = d.snapshot_at ? `Chu kỳ đã publish: cài đặt chỉ xem (bản lưu lúc publish ${fmt(d.snapshot_at.slice(0, 10))})` : null
  const can = d.allowed_actions.includes('save_settings')
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="space-y-0.5">
          {kept
            ? <p id="ns-kept" className="flex items-center gap-1.5 text-sm font-medium"><Lock aria-hidden className="size-4 text-muted-foreground" />{kept}</p>
            : <p className="text-sm text-muted-foreground">Cài đặt chung cho các campus chưa publish. Guideline chỉ để tham chiếu và cảnh báo, không chặn publish (BR-27.1).</p>}
          {!kept && <p className="text-sm text-muted-foreground">Cập nhật lần cuối: {d.updated_at ? `${fmtAt(d.updated_at)} bởi ${d.updated_by}` : '—'}</p>}
        </div>
        {(can || kept) && (
          <Button variant="outline" disabled={!can} onClick={onEdit} aria-describedby={kept ? 'ns-kept' : undefined}><Pencil className="size-4" />Sửa</Button>
        )}
      </div>
      <div className="grid gap-5 xl:grid-cols-2">
        <Block title="Guideline distribution" note={`Điểm TB bell curve chuẩn ${Number(d.ideal_mean).toFixed(2)}`}>
          <DataTable label="Guideline distribution" rows={d.guideline} columns={guideCols} rowKey={(g) => g.level_code} paged={false} />
          <p className="text-sm text-muted-foreground">{example(d.guideline)}</p>
        </Block>
        <div className="space-y-5">
          <Block title="Số nhân viên tối thiểu của campus" note="Campus ít nhân viên hơn thì không có mức gợi ý tự động (BR-25.2).">
            <p className="text-3xl font-bold tabular-nums text-tertiary">{d.min_pool_size} <span className="text-sm font-normal text-muted-foreground">nhân viên</span></p>
          </Block>
          <CollapseFrame title={`Danh mục mức chuẩn hóa · ${d.levels.length} mức (cố định)`} open={levelsOpen} onToggle={() => setLevelsOpen(!levelsOpen)}>
            <p className="text-sm text-muted-foreground">Các mức Corporate HR chọn khi áp mức cho campus hoặc cho từng nhân viên (BR-23.1).</p>
            <DataTable label="Danh mục mức chuẩn hóa" rows={d.levels} columns={levelCols} rowKey={(l) => l.level_code} paged={false} />
          </CollapseFrame>
        </div>
      </div>
    </div>
  )
}
