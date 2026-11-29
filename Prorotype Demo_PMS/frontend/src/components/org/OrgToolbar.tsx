import { type ReactNode, useMemo, useState } from 'react'
import { ListTree, Network } from 'lucide-react'
import type { DirectoryRow } from '@/data/org'
import { FOCUS_RING } from '@/lib/focus'
import { fold } from '@/lib/format'
import type { Layout } from '@/lib/orgLayout'
import type { Opt } from '@/components/Pick'
import FilterBar, { type FilterField } from '@/components/ds/FilterBar'
import SearchBox from '@/components/ds/SearchBox'

export type View = 'org' | 'report'

type Props = {
  view: View
  onView: (v: View) => void
  layout: Layout
  onLayout: (l: Layout) => void
  depts: Opt[]
  dept: string
  onDept: (d: string) => void
  category: string
  onCategory: (c: string) => void
  people: DirectoryRow[] | null
  onFind: (r: DirectoryRow) => void
}

const SEGMENT = 'inline-flex h-9 items-center gap-0.5 rounded-lg border bg-card p-0.5 shadow-xs'
const seg = (on: boolean) => `inline-flex h-full items-center gap-1.5 rounded-md px-2.5 text-sm font-medium transition-colors ${FOCUS_RING} ${on
  ? 'bg-primary/10 text-primary' : 'text-muted-foreground hover:bg-accent hover:text-foreground'}`

/** Toolbar of 7.1 (CR-002; CR-008 round 5 = the FilterBar pattern): person search, "Bộ lọc" (Department, Category),
 *  then the two view switches on the right (view mode, horizontal / vertical layout), which are not filters.
 *  Search uses the 7.2 list, so it only finds people inside the user's scope (PM-02); accents are optional. */
export default function OrgToolbar(p: Props) {
  const fields: FilterField[] = [
    { key: 'dept', label: 'Department', value: p.dept, onChange: p.onDept, options: [{ value: '', label: 'Tất cả' }, ...p.depts] },
    // Category filters people, so it only counts in the reporting-line view; in the org view it shows as "Tất cả" and
    // makes no chip, but the choice is kept for when the user switches back (reviewer CR008_1 finding 6).
    { key: 'category', label: 'Category', value: p.view === 'report' ? p.category : '', onChange: p.onCategory, disabled: p.view !== 'report',
      options: [{ value: '', label: 'Tất cả' }, { value: 'Academic', label: 'Academic' }, { value: 'Non-Academic', label: 'Non-Academic' }],
      hint: p.view !== 'report' ? 'Category lọc người, chỉ dùng ở chế độ Theo quan hệ báo cáo.' : undefined },
  ]
  return (
    <FilterBar fields={fields} search={p.people ? <PersonSearch people={p.people} onFind={p.onFind} /> : undefined}
      aside={<>
        <div role="group" aria-label="Chế độ xem" className={SEGMENT}>
          <Segment on={p.view === 'org'} onClick={() => p.onView('org')}>Theo tổ chức</Segment>
          <Segment on={p.view === 'report'} onClick={() => p.onView('report')}>Theo quan hệ báo cáo</Segment>
        </div>
        <div role="group" aria-label="Hướng sơ đồ" className={SEGMENT}>
          <Segment on={p.layout === 'horizontal'} onClick={() => p.onLayout('horizontal')} label="Xếp ngang"><ListTree className="size-4" /></Segment>
          <Segment on={p.layout === 'vertical'} onClick={() => p.onLayout('vertical')} label="Xếp dọc"><Network className="size-4" /></Segment>
        </div>
      </>} />
  )
}

function Segment({ on, onClick, label, children }: { on: boolean; onClick: () => void; label?: string; children: ReactNode }) {
  return <button type="button" aria-pressed={on} aria-label={label} title={label} onClick={onClick} className={seg(on)}>{children}</button>
}

function PersonSearch({ people, onFind }: { people: DirectoryRow[]; onFind: (r: DirectoryRow) => void }) {
  const [q, setQ] = useState('')
  const [open, setOpen] = useState(false)
  const hits = useMemo(() => {
    const f = fold(q.trim())                                       // "ngoc" finds Tạ Bảo Ngọc
    return f ? people.filter((r) => fold(`${r.full_name} ${r.emp_code}`).includes(f)).slice(0, 8) : []
  }, [people, q])
  return (
    <div className="relative">
      <SearchBox value={q} label="Tìm người" placeholder="Tìm theo tên hoặc mã nhân viên"
        onChange={(v) => { setQ(v); setOpen(true) }} onFocus={() => setOpen(true)} onBlur={() => setTimeout(() => setOpen(false), 150)} />
      {open && q.trim() && (
        <ul className="absolute right-0 top-full z-20 mt-1 w-full overflow-hidden rounded-lg border bg-popover shadow-md">
          {hits.length === 0 && <li className="px-3 py-2 text-sm text-muted-foreground">Không tìm thấy trong phạm vi của bạn</li>}
          {hits.map((r) => (
            <li key={r.emp_code}>
              <button type="button" className={`w-full px-3 py-2 text-left hover:bg-accent ${FOCUS_RING}`} onMouseDown={(e) => e.preventDefault()}
                onClick={() => { onFind(r); setQ(''); setOpen(false) }}>
                <div className="text-sm font-medium">{r.full_name} <span className="text-muted-foreground">· {r.emp_code}</span></div>
                <div className="text-xs text-muted-foreground">{r.org_code} · {r.dept_name} · {r.designation}</div>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
