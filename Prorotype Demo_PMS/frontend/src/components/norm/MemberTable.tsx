import { useMemo, useState } from 'react'
import { ArrowDown, ArrowUp, SearchX, SlidersHorizontal } from 'lucide-react'
import type { Board, Member } from '@/data/normalization'
import { fold } from '@/lib/format'
import { FOCUS_RING } from '@/lib/focus'
import { LEVEL_CODES, codeOfPct, pctText, score4, stepLevel } from '@/lib/norm'
import DataTable, { type Column } from '@/components/ds/DataTable'
import EmptyState from '@/components/ds/EmptyState'
import FilterBar, { type FilterField } from '@/components/ds/FilterBar'
import ListPanel from '@/components/ds/ListPanel'
import PersonCell from '@/components/ds/PersonCell'
import RowActions from '@/components/ds/RowActions'
import SearchBox from '@/components/ds/SearchBox'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'

type Props = {
  b: Board; level: string; onPerson: (m: Member, code: string | null) => void; onPool: () => void; onOpen: (m: Member) => void
  applied: string; onApplied: (v: string) => void          // filter "Áp mức": '' | 'done' | 'pending' (Pre-Normalized)
}

const ALL = { value: '', label: 'Tất cả' }
const chip = 'inline-flex h-6 items-center rounded-full bg-secondary px-2.5 text-xs font-medium text-secondary-foreground'
const APPLIED = [ALL, { value: 'done', label: 'Đã áp mức' }, { value: 'pending', label: 'Chưa áp mức' }]
const SELF = [ALL, { value: 'yes', label: 'Có' }, { value: 'no', label: 'Không' }]
const pending = (m: Member) => m.status === 'Pre-Normalized'

/** People of the campus (sample UI table; docx Bảng 41 "Final Rating có nút ↑ ↓"): # · person · category · Year-End score and
 *  rating · Final Rating with ↑ ↓ (one step of the 7 levels for this person, then the drawer asks the reason, BR-24.2) ·
 *  level applied (campus / own, its tooltip names the base score: always from the score before normalization, CR-033 B3) ·
 *  score after · Normalized Rating · changed · Thiếu Self Rating (Có / Không, CR-034 B11) · status · ⋮. Without a level the
 *  column Mức áp says "Chưa áp mức", and "Chưa áp mức · vào sau khi áp mức campus" for a late entry (DR-25). Category,
 *  "Áp mức" (Chưa áp mức = Pre-Normalized, set by "Xem trong bảng" of the confirm box of Publish, CR-033 B5), "Thiếu Self
 *  Rating" and the level cards only filter this table (BR-25.1); the numbers above stay those of the whole campus. */
export default function MemberTable({ b, level, applied, onApplied, onPerson, onPool, onOpen }: Props) {
  const [q, setQ] = useState('')
  const [cat, setCat] = useState('')
  const [self, setSelf] = useState('')
  const can = b.allowed_actions.includes('apply_person')
  const rows = useMemo(() => {
    const s = fold(q.trim())
    return b.members.filter((m) => (!s || fold(`${m.full_name} ${m.emp_code}`).includes(s)) && (!cat || m.category === cat)
      && (!level || (m.post_level ?? m.pre_norm_level) === level) && (!applied || (applied === 'pending') === pending(m))
      && (!self || (self === 'yes') === m.self_missing))
  }, [b.members, q, cat, level, applied, self])
  const fields: FilterField[] = [{ key: 'cat', label: 'Category', value: cat, onChange: setCat,
    options: [ALL, { value: 'Academic', label: 'Academic' }, { value: 'Non-Academic', label: 'Non-Academic' }] },
  { key: 'applied', label: 'Áp mức', value: applied, onChange: onApplied, options: APPLIED },
  { key: 'self', label: 'Thiếu Self Rating', value: self, onChange: setSelf, options: SELF }]
  const arrow = (m: Member, dir: 1 | -1) => {
    const next = stepLevel(m.own_pct !== null ? codeOfPct(m.own_pct) : codeOfPct(m.pct), dir, LEVEL_CODES)
    const Icon = dir > 0 ? ArrowUp : ArrowDown
    const words = dir > 0 ? 'Tăng một mức' : 'Giảm một mức'
    return (
      <button type="button" disabled={!can || !next} onClick={() => onPerson(m, next)} aria-label={`${words}: ${m.full_name}`}
        title={next ? `${words} (${pctText(String(LEVEL_CODES.indexOf(next) * 0.05 - 0.15))})` : words}
        className={`inline-flex size-6 items-center justify-center rounded-full border text-muted-foreground hover:text-foreground disabled:opacity-40 ${FOCUS_RING}`}>
        <Icon aria-hidden className="size-3.5" />
      </button>
    )
  }
  const cols: Column<Member>[] = [
    { key: 'name', header: 'Nhân viên', cell: (m) => <PersonCell name={m.full_name} sub={`${m.emp_code} · ${m.designation}`} /> },
    { key: 'cat', header: 'Category', width: '8rem', cell: (m) => m.category ?? '—' },
    { key: 'pre', header: 'Điểm Year-End', width: '7rem', align: 'center',
      cell: (m) => <span title={m.pre_norm_score ?? undefined} className="tabular-nums">{score4(m.pre_norm_score) ?? '—'}</span> },
    { key: 'ye', header: 'Year-End Rating', width: '7rem', align: 'center', cell: (m) => m.pre_norm_level ?? '—' },
    { key: 'final', header: 'Final Rating', width: '9rem', align: 'center', cell: (m) => (
      <span className="inline-flex items-center gap-1.5">
        <span className="min-w-7 font-semibold">{m.post_level ?? '—'}</span>{arrow(m, 1)}{arrow(m, -1)}
      </span>) },
    { key: 'pct', header: 'Mức áp', width: '11rem', wrap: true, cell: (m) => (m.pct === null
      ? <span className="text-muted-foreground">{m.late_entry ? 'Chưa áp mức · vào sau khi áp mức campus' : 'Chưa áp mức'}</span>
      : <span title={`Tính từ điểm gốc ${score4(m.pre_norm_score)}`} className="inline-flex items-center gap-1.5 tabular-nums">
          {pctText(m.pct)}<span className={chip}>{m.own_pct !== null ? 'Riêng' : 'Theo campus'}</span></span>) },
    { key: 'post', header: 'Điểm sau', width: '6rem', align: 'center',
      cell: (m) => <span title={m.post_score ?? undefined} className="tabular-nums">{score4(m.post_score) ?? '—'}</span> },
    { key: 'norm', header: 'Normalized Rating', width: '8rem', align: 'center', cell: (m) => m.post_level ?? '—' },
    { key: 'changed', header: 'Đổi rating', width: '6rem', align: 'center', cell: (m) => (m.changed ? 'Có' : '—') },
    { key: 'self', header: 'Thiếu Self Rating', width: '9rem', align: 'center', cell: (m) => (m.self_missing ? 'Có' : 'Không') },
    { key: 'status', header: 'Status', width: '8rem', cell: (m) => <StatusBadge entity="Goal Sheet" status={m.status} /> },
  ]
  return (
    <ListPanel
      toolbar={<FilterBar fields={fields} onReset={() => { setCat(''); setSelf(''); onApplied('') }}
        search={<SearchBox value={q} onChange={setQ} label="Tìm nhân viên" placeholder="Tìm tên hoặc mã nhân viên…" />}
        aside={b.allowed_actions.includes('apply_pool') && <Button onClick={onPool}><SlidersHorizontal className="size-4" />Áp mức cho campus</Button>} />}>
      {rows.length === 0
        ? <EmptyState bare icon={SearchX} title="Không có nhân viên nào khớp" text="Thử bỏ bớt bộ lọc, bỏ chọn thẻ mức hoặc đổi từ khóa tìm." />
        : <DataTable label="Nhân viên trong campus" rows={rows} columns={cols} rowKey={(m) => m.goal_sheet_id} lock={1}
            resetKey={`${q}|${cat}|${level}|${applied}`} onOpen={onOpen}
            actions={(m) => <RowActions label={m.full_name} detail={`/goal-setting/${m.goal_sheet_id}?tab=year-end`}
              actions={can ? [{ key: 'edit', label: 'Chỉnh mức riêng', icon: SlidersHorizontal, onClick: () => onPerson(m, null) }] : []} />} />}
    </ListPanel>
  )
}
