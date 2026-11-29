import { useMemo, useState } from 'react'
import { CalendarPlus, SearchX } from 'lucide-react'
import { errorText } from '@/data/api'
import { useCycles } from '@/data/cycles'
import { useActivate } from '@/data/useActivate'
import { CAMPUSES } from '@/lib/campuses'
import { fold } from '@/lib/format'
import { useStampFilter } from '@/lib/useStampFilter'
import { STATES } from '@/lib/status.generated'
import CycleDrawer, { type CycleDrawerOpen } from '@/components/config/CycleDrawer'
import CycleTable from '@/components/config/CycleTable'
import EmptyState from '@/components/ds/EmptyState'
import FilterBar, { type FilterField } from '@/components/ds/FilterBar'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import SearchBox from '@/components/ds/SearchBox'
import StatusTabs, { statusTabs } from '@/components/ds/StatusTabs'
import PageHeader from '@/components/PageHeader'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'

const ALL = { value: '', label: 'Tất cả' }

/** Menu 8.2 Appraisal Cycle, list (PM-09): Campus HR sees and manages the cycles of his campus; Corporate HR reads
 *  every campus. Activation fixes the Active policy of campus + year (BR-35.5). */
export default function CycleList() {
  const list = useCycles()
  const [drawer, setDrawer] = useState<CycleDrawerOpen>(null)
  const { activate, refused } = useActivate()
  const [q, setQ] = useState('')
  const [campus, setCampus] = useState('')
  const [year, setYear] = useState('')
  const [status, setStatus] = useState('')
  const all = useMemo(() => list.data?.rows ?? [], [list.data])
  const campuses = [...new Set(all.map((c) => c.org_code))]
  const stamp = useStampFilter(all)
  const fields: FilterField[] = [
    { key: 'campus', label: 'Campus', value: campus, onChange: setCampus,
      options: [ALL, ...CAMPUSES.filter((c) => campuses.includes(c)).map((c) => ({ value: c, label: c }))] },
    { key: 'year', label: 'Năm', value: year, onChange: setYear,
      options: [ALL, ...[...new Set(all.map((c) => c.appraisal_year))].map((y) => ({ value: String(y), label: String(y) }))] },
    ...stamp.fields,
  ]
  const found = useMemo(() => {
    const s = fold(q.trim())
    return all.filter((c) => (!s || fold(`${c.cycle_code} ${c.cycle_name}`).includes(s)) && (!campus || c.org_code === campus)
      && (!year || String(c.appraisal_year) === year) && stamp.match(c))
  }, [all, q, campus, year, stamp.key]) // eslint-disable-line react-hooks/exhaustive-deps
  const rows = found.filter((c) => !status || c.status === status)
  return (
    <div className="space-y-5">
      <PageHeader title="Appraisal Cycle" count={list.isSuccess ? `${rows.length} chu kỳ` : undefined}
        description="Chu kỳ đánh giá của từng campus." />
      {refused && <p role="alert" className="text-sm text-destructive">{refused}</p>}
      <ListPanel
        tabs={list.isSuccess && <StatusTabs label="Lọc theo status" items={statusTabs(found, STATES['Appraisal Cycle'], (c) => c.status)} value={status} onChange={setStatus} />}
        toolbar={<FilterBar fields={fields} onReset={() => { setCampus(''); setYear(''); stamp.reset() }}
          search={<SearchBox value={q} onChange={setQ} label="Tìm chu kỳ" placeholder="Tìm mã hoặc tên chu kỳ…" />}
          aside={list.data?.can_create && <Button onClick={() => setDrawer({ mode: 'new' })}><CalendarPlus className="size-4" />Tạo chu kỳ</Button>} />}>
        {list.isError && <PanelNote><p className="text-sm text-destructive">Không tải được danh sách chu kỳ: {errorText(list.error)}</p></PanelNote>}
        {list.isLoading && <PanelNote><div className="space-y-2">{[0, 1, 2, 3, 4].map((i) => <Skeleton key={i} className="h-12 w-full" />)}</div></PanelNote>}
        {list.isSuccess && (rows.length === 0
          ? <EmptyState bare icon={SearchX} title="Không có chu kỳ nào khớp" text="Thử đổi tab status, bỏ bớt bộ lọc hoặc đổi từ khóa tìm." />
          : <CycleTable rows={rows} resetKey={`${status}|${q}|${campus}|${year}|${stamp.key}`}
              onClone={(c) => setDrawer({ mode: 'clone', from: c.id, year: c.appraisal_year + 1 })}
              onActivate={(c) => activate(c.id, `${c.cycle_code} ${c.org_code}`)} />)}
      </ListPanel>
      <CycleDrawer open={drawer} onClose={() => setDrawer(null)} />
    </div>
  )
}
