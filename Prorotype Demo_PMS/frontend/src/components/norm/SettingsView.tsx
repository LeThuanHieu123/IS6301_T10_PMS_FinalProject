import type { ReactNode } from 'react'
import { Pencil } from 'lucide-react'
import { errorText } from '@/data/api'
import { type NormSettings, useNormSettings } from '@/data/normalization'
import { fmtAt } from '@/lib/stamps'
import { pctText, shareText } from '@/lib/norm'
import DataTable, { type Column } from '@/components/ds/DataTable'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'

type Guide = NormSettings['guideline'][number]
type Level = NormSettings['levels'][number]

const guideCols: Column<Guide>[] = [
  { key: 'level', header: 'Mức', width: '5rem', cell: (g) => <span className="font-semibold">{g.level_code}</span> },
  { key: 'points', header: 'Điểm', width: '5rem', align: 'center', cell: (g) => g.points },
  { key: 'share', header: 'Tỷ lệ chuẩn', width: '8rem', align: 'center', cell: (g) => shareText(g.standard_share) },
  { key: 'tol', header: 'Dung sai', width: '8rem', align: 'center', cell: (g) => `± ${shareText(g.tolerance)}` },
]
const levelCols: Column<Level>[] = [
  { key: 'code', header: 'Mã', width: '7rem', cell: (l) => <span className="font-mono text-xs">{l.level_code}</span> },
  { key: 'name', header: 'Tên mức', cell: (l) => l.name },
  { key: 'pct', header: '%', width: '6rem', align: 'center', cell: (l) => pctText(l.pct) },
]

/** One framed block: a title, a line under it, the content. */
function Block({ title, note, children }: { title: string; note: string; children: ReactNode }) {
  return (
    <section aria-label={title} className="space-y-3 rounded-xl border bg-card p-5 shadow-xs">
      <div><h2 className="text-base font-semibold">{title}</h2><p className="text-sm text-muted-foreground">{note}</p></div>
      {children}
    </section>
  )
}

/** Tab "Cài đặt chuẩn hóa" of menu 4 (PM-36; BR-27.1, BR-25.2, BR-23.1; CR-033, decision 0035 B7): read only, one block
 *  each: the guideline (standard share ± tolerance of each level), the minimum people of a campus, the 7 levels. "Sửa"
 *  (backend `save_settings`) opens the settings drawer. The settings are one for every campus, so this tab works even
 *  when the campus shown has not opened its normalization. */
export default function SettingsView({ onEdit }: { onEdit: () => void }) {
  const s = useNormSettings()
  if (s.isLoading) return <Skeleton className="h-64 w-full" />
  if (s.isError || !s.data) return <p className="text-sm text-destructive">Không tải được cài đặt chuẩn hóa: {errorText(s.error)}</p>
  const d = s.data
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <p className="text-sm text-muted-foreground">Cài đặt chung cho mọi campus. Guideline chỉ để tham chiếu và cảnh báo, không chặn publish (BR-27.1).</p>
          <p className="text-sm text-muted-foreground">Cập nhật lần cuối: {d.updated_at ? `${fmtAt(d.updated_at)} bởi ${d.updated_by}` : '—'}</p>
        </div>
        {d.allowed_actions.includes('save_settings') && <Button variant="outline" onClick={onEdit}><Pencil className="size-4" />Sửa</Button>}
      </div>
      <div className="grid gap-5 xl:grid-cols-2">
        <Block title="Guideline distribution" note={`Điểm TB bell curve chuẩn ${Number(d.ideal_mean).toFixed(2)}`}>
          <DataTable label="Guideline distribution" rows={d.guideline} columns={guideCols} rowKey={(g) => g.level_code} paged={false} />
        </Block>
        <div className="space-y-5">
          <Block title="Số người tối thiểu của campus" note="Campus ít người hơn thì không có mức gợi ý tự động (BR-25.2).">
            <p className="text-3xl font-bold tabular-nums text-tertiary">{d.min_pool_size} <span className="text-sm font-normal text-muted-foreground">người</span></p>
          </Block>
          <Block title="Danh mục mức chuẩn hóa" note="Cố định 7 mức −15% … +15% (BR-23.1).">
            <DataTable label="Danh mục mức chuẩn hóa" rows={d.levels} columns={levelCols} rowKey={(l) => l.level_code} paged={false} />
          </Block>
        </div>
      </div>
    </div>
  )
}
