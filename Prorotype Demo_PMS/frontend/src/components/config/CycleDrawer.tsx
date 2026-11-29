import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { useAuth } from '@/data/auth'
import { errorText } from '@/data/api'
import { type Cycle, type CycleIn, createCycle, saveCycle, useClonePreview } from '@/data/cycles'
import { CAMPUSES } from '@/lib/campuses'
import { MILESTONES } from '@/lib/cycleMilestones'
import CycleForm from '@/components/config/CycleForm'
import FormDrawer from '@/components/ds/FormDrawer'
import FormField from '@/components/ds/FormField'
import { Input } from '@/components/ui/input'
import { Skeleton } from '@/components/ui/skeleton'

/** What the drawer opens: a new cycle, a clone of cycle `from` into `year`, or the cycle to edit. */
export type CycleDrawerOpen = { mode: 'new' } | { mode: 'clone'; from: number; year: number } | { mode: 'edit'; cycle: Cycle } | null

const toForm = (c: Cycle): CycleIn => ({ org_code: c.org_code, cycle_name: c.cycle_name, description: c.description, ...Object.fromEntries(MILESTONES.map((m) => [m.field, c[m.field]])) })

/** Tạo chu kỳ / Clone / Sửa of menu 8.2 in one drawer (decision 0013 A3). Clone: the backend moves the source's dates to
 *  the chosen year and never copies its policy (BR-35.5); the clone keeps the campus of its source. Campus HR: his
 *  campus; Corporate HR picks the campus of a new cycle (DR-45). Code made on save (DR-44); a new cycle is Draft and
 *  opens on its page. Editing: only the fields the backend lists (editable_fields). */
export default function CycleDrawer({ open, onClose }: { open: CycleDrawerOpen; onClose: () => void }) {
  const { me } = useAuth()
  const navigate = useNavigate()
  const qc = useQueryClient()
  const [picked, setYear] = useState(0)
  useEffect(() => setYear(0), [open])
  const from = open?.mode === 'clone' ? open.from : undefined
  const year = picked || (open?.mode === 'clone' ? open.year : 0)       // the year typed, else the one proposed (source + 1)
  const preview = useClonePreview(from, year)
  const editing = open?.mode === 'edit' ? open.cycle : null
  const thisYear = Number((me?.today ?? '2026').slice(0, 4))
  const atCampus = (CAMPUSES as readonly string[]).includes(me?.org_code ?? '')
  const blank: CycleIn = { org_code: atCampus ? me?.org_code : null, cycle_name: `Appraisal Year ${thisYear}`, start_date: `${thisYear}-01-01`, end_date: `${thisYear}-12-31` }
  const submit = async (v: CycleIn) => {
    const r = editing ? await saveCycle(editing.id, v) : await createCycle({ ...v, clone_from_id: from ?? null })
    if (r.error) toast.error(errorText(r.error))
    else {
      toast.success(editing ? `Đã lưu ${editing.cycle_code} ${editing.org_code}` : `Đã tạo ${r.data?.cycle_code} ${r.data?.org_code} (Draft)`)
      ;['cycles', 'cycle', 'cycle-history'].forEach((k) => qc.invalidateQueries({ queryKey: [k] }))
      onClose()
      if (!editing) navigate(`/config/cycle/${r.data!.id}`)
    }
    return r
  }
  const title = editing ? `Sửa ${editing.cycle_code} ${editing.org_code}` : from ? 'Clone chu kỳ' : 'Tạo chu kỳ'
  const description = editing
    ? (editing.status === 'Draft' ? 'Chu kỳ Draft: sửa được mọi mốc.' : 'Chỉ sửa được các ô còn mở theo giai đoạn của chu kỳ.')
    : from ? 'Mốc của chu kỳ nguồn dời sang năm mới; policy được chốt lúc kích hoạt (BR-35.5).' : 'Chu kỳ mới ở Draft; mã do hệ thống sinh khi lưu.'
  return (
    <FormDrawer open={!!open} onClose={onClose} size="lg" title={title} description={description}>
      {from !== undefined && (
        <FormField id="cn-year" label="Năm của chu kỳ mới" className="mb-5 w-48" note="Cùng ngày và tháng với chu kỳ nguồn">
          <Input id="cn-year" type="number" value={year} aria-describedby="cn-year-msg" onChange={(e) => setYear(Number(e.target.value))} />
        </FormField>
      )}
      {from !== undefined && preview.isLoading && <Skeleton className="h-96 w-full" />}
      {from !== undefined && preview.isError && <p className="text-sm text-destructive">Không clone được: {errorText(preview.error)}</p>}
      {editing && (
        <CycleForm key={editing.id} initial={toForm(editing)} code={editing.cycle_code} editable={editing.editable_fields} stamps={editing}
          submitLabel="Lưu chu kỳ" onSubmit={submit} onCancel={onClose} />
      )}
      {open && !editing && (from === undefined || preview.data) && (
        <CycleForm key={`${from}-${year}`} initial={preview.data ?? blank} chooseCampus={from === undefined && !atCampus} editable="all"
          submitLabel={from ? 'Tạo bản clone' : 'Tạo chu kỳ'} onSubmit={submit} onCancel={onClose} />
      )}
    </FormDrawer>
  )
}
