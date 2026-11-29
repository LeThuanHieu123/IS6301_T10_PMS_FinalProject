import { useMemo, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { FilePlus2, SearchX } from 'lucide-react'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { deletePolicy, type PolicyRow, usePolicies } from '@/data/policies'
import { CAMPUSES } from '@/lib/campuses'
import { fold } from '@/lib/format'
import { useStampFilter } from '@/lib/useStampFilter'
import { STATES } from '@/lib/status.generated'
import ConfirmDelete from '@/components/config/ConfirmDelete'
import PolicyDrawer, { type PolicyDrawerOpen } from '@/components/config/PolicyDrawer'
import PolicyTable from '@/components/config/PolicyTable'
import EmptyState from '@/components/ds/EmptyState'
import FilterBar, { type FilterField } from '@/components/ds/FilterBar'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import SearchBox from '@/components/ds/SearchBox'
import StatusTabs, { statusTabs } from '@/components/ds/StatusTabs'
import PageHeader from '@/components/PageHeader'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'

const ALL = { value: '', label: 'Tất cả' }

/** Menu 8.1 Appraisal Policy, list (PM-10). Corporate HR sees every policy and manages them; Campus HR sees the
 *  policies that are Active for his campus or fixed into a cycle of his campus (BR-35.1), read only. */
export default function PolicyList() {
  const list = usePolicies()
  const qc = useQueryClient()
  const [drawer, setDrawer] = useState<PolicyDrawerOpen>(null)
  const [q, setQ] = useState('')
  const [year, setYear] = useState('')
  const [status, setStatus] = useState('')
  const [campus, setCampus] = useState('')
  const [toDelete, setToDelete] = useState<PolicyRow | null>(null)
  const all = useMemo(() => list.data?.rows ?? [], [list.data])
  const stamp = useStampFilter(all)
  const fields: FilterField[] = [
    { key: 'year', label: 'Năm', value: year, onChange: setYear,
      options: [ALL, ...[...new Set(all.map((p) => p.appraisal_year))].map((y) => ({ value: String(y), label: String(y) }))] },
    { key: 'campus', label: 'Campus áp dụng', value: campus, onChange: setCampus, options: [ALL, ...CAMPUSES.map((c) => ({ value: c, label: c }))] },
    ...stamp.fields,
  ]
  const found = useMemo(() => {
    const s = fold(q.trim())
    return all.filter((p) => (!s || fold(`${p.policy_code} ${p.policy_name}`).includes(s)) && (!year || String(p.appraisal_year) === year)
      && (!campus || p.campuses.includes(campus)) && stamp.match(p))
  }, [all, q, year, campus, stamp.key]) // eslint-disable-line react-hooks/exhaustive-deps
  const rows = found.filter((p) => !status || p.status === status)
  const remove = async () => {
    if (!toDelete) return
    const { error } = await deletePolicy(toDelete.policy_code)
    if (error) toast.error(errorText(error))
    else toast.success(`Đã xóa ${toDelete.policy_code}`)
    setToDelete(null)
    qc.invalidateQueries({ queryKey: ['policies'] })
  }
  return (
    <div className="space-y-5">
      <PageHeader title="Appraisal Policy" count={list.isSuccess ? `${rows.length} policy` : undefined}
        description="Tham số chấm điểm của từng năm, từng campus." />
      <ListPanel
        tabs={list.isSuccess && <StatusTabs label="Lọc theo status" items={statusTabs(found, STATES['Appraisal Policy'], (p) => p.status)} value={status} onChange={setStatus} />}
        toolbar={<FilterBar fields={fields} onReset={() => { setYear(''); setCampus(''); stamp.reset() }}
          search={<SearchBox value={q} onChange={setQ} label="Tìm policy" placeholder="Tìm mã hoặc tên policy…" />}
          aside={list.data?.can_create && <Button onClick={() => setDrawer({ mode: 'new' })}><FilePlus2 className="size-4" />Tạo policy</Button>} />}>
        {list.isError && <PanelNote><p className="text-sm text-destructive">Không tải được danh sách policy: {errorText(list.error)}</p></PanelNote>}
        {list.isLoading && <PanelNote><div className="space-y-2">{[0, 1, 2, 3].map((i) => <Skeleton key={i} className="h-12 w-full" />)}</div></PanelNote>}
        {list.isSuccess && (rows.length === 0
          ? <EmptyState bare icon={SearchX} title="Không có policy nào khớp" text={all.length ? 'Thử đổi tab status, bỏ bớt bộ lọc hoặc đổi từ khóa tìm.' : 'Campus của bạn chưa có policy Active hoặc policy đã chốt vào chu kỳ.'} />
          : <PolicyTable rows={rows} resetKey={`${status}|${q}|${year}|${campus}|${stamp.key}`} onClone={(code) => setDrawer({ mode: 'clone', from: code })} onDelete={setToDelete} />)}
      </ListPanel>
      <PolicyDrawer open={drawer} onClose={() => setDrawer(null)} />
      <ConfirmDelete open={!!toDelete} onClose={() => setToDelete(null)} onConfirm={remove} confirm="Xóa policy"
        title={`Xóa ${toDelete?.policy_code ?? ''}?`}
        text="Policy và toàn bộ History của nó bị xóa hẳn, không lấy lại được. Chỉ xóa được policy chưa chốt vào chu kỳ nào (BR-35.8)." />
    </div>
  )
}
