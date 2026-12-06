import { CircleCheck } from 'lucide-react'
import type { LevelRow, Member, Preview } from '@/data/normalization'
import { LINE, devText, score4, shareText } from '@/lib/norm'
import { OFF_GUIDELINE } from '@/lib/status'
import DataTable, { type Column } from '@/components/ds/DataTable'

type Props = { preview: Preview | null; person: Member | null }

const signed = (n: number) => (n > 0 ? `+${n}` : n < 0 ? `−${Math.abs(n)}` : '0')
const cols: Column<LevelRow>[] = [
  { key: 'level', header: 'Mức', width: '4rem', cell: (r) => <span className="font-semibold">{r.level_code}</span> },
  { key: 'ideal', header: LINE.ideal, width: '10rem', cell: (r) => `${r.expected_people} nhân viên (${shareText(r.standard_share)})` },
  { key: 'final', header: LINE.final, width: '10rem', cell: (r) => `${r.post_count} nhân viên (${shareText(r.post_share)})` },
  { key: 'dev', header: 'Lệch', width: '10rem', cell: (r) => (r.post_warn
    ? <span className={OFF_GUIDELINE.text}>{signed(r.post_count - r.expected_people)} nhân viên ({devText(r.post_deviation)})</span>
    : <span className="inline-flex items-center gap-1 font-semibold text-green-800 dark:text-green-300"><CircleCheck aria-hidden className="size-4" />Đạt</span>) },
]

/** "Xem trước" of the drawer Áp mức (BR-28.1; CR-034, decision 0036 B12): nothing is saved until "Áp mức". Two big lines:
 *  how many people change rating ("16 / 19 nhân viên đổi rating"; for one person his Normalized Rating and score after) and
 *  "Mức lệch guideline: 5 → 4" (levels whose Final is off now → with the level tried, from the backend); then a small
 *  table of every level off before or after: Ideal (Standard) · Final (Post Norm) with the level tried · Lệch in whole
 *  people and % (a level no longer off says "Đạt"). */
export default function LevelPreview({ preview, person }: Props) {
  if (!preview) return <p className="text-sm text-muted-foreground">Đang tính…</p>
  const mine = person && preview.members.find((m) => m.emp_code === person.emp_code)
  const off = new Set([...preview.off_before, ...preview.off_after])
  const rows = [...preview.distribution].reverse().filter((r) => off.has(r.level_code))
  return (
    <div className="space-y-4">
      <div className="space-y-1">
        {person
          ? <p className="text-lg font-semibold">Normalized Rating {mine?.post_level ?? '—'}{mine?.changed ? ' (đổi rating)' : ''}</p>
          : <p className="text-lg font-semibold tabular-nums">{preview.changed_count} / {preview.people} nhân viên đổi rating</p>}
        <p className="text-lg font-semibold tabular-nums">Mức lệch guideline: {preview.off_before.length} → {preview.off_after.length}</p>
        {mine && <p className="text-sm text-muted-foreground">Điểm sau {score4(mine.post_score) ?? '—'}, tính từ điểm gốc {score4(person?.pre_norm_score)}, không cộng dồn các vòng trước.</p>}
      </div>
      {rows.length
        ? <DataTable label="Các mức lệch guideline khi áp mức này" rows={rows} columns={cols} rowKey={(r) => r.level_code} paged={false} />
        : <p className="text-sm text-muted-foreground">Không mức nào lệch guideline.</p>}
    </div>
  )
}
