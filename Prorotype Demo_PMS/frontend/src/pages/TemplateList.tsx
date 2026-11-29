import { useMemo, useState } from 'react'
import { useSearchParams } from 'react-router'
import { useQueryClient } from '@tanstack/react-query'
import { FilePlus2, SearchX, TriangleAlert } from 'lucide-react'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { useCampusRequests } from '@/data/campus'
import { type TemplateRow, deleteTemplate, useTemplates } from '@/data/templates'
import { CATEGORIES, categoryCounts } from '@/lib/categories'
import { fold } from '@/lib/format'
import { useCycleParam } from '@/lib/useCycleParam'
import { useStampFilter } from '@/lib/useStampFilter'
import { STATES } from '@/lib/status.generated'
import ConfirmDelete from '@/components/config/ConfirmDelete'
import CycleSelect from '@/components/ds/CycleSelect'
import EmptyState from '@/components/ds/EmptyState'
import FilterBar, { type FilterField } from '@/components/ds/FilterBar'
import FilterCards from '@/components/ds/FilterCards'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import SearchBox from '@/components/ds/SearchBox'
import StatusTabs, { statusTabs } from '@/components/ds/StatusTabs'
import TemplateDrawer, { type TemplateDrawerOpen } from '@/components/template/TemplateDrawer'
import TemplateTable from '@/components/template/TemplateTable'
import RequestGroups, { WaitingPill } from '@/components/campus/RequestGroups'
import PageHeader from '@/components/PageHeader'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

const ALL = { value: '', label: 'Tất cả' }

/** Menu 2.2 Designation Based Template Library, list (PM-05), laid out like the sample UI (CR-013 mục 3): status tabs
 *  with counts, search + Bộ lọc + Tạo template, table, page foot. Corporate HR sees every template and manages the bản
 *  gốc; Campus HR sees the Published and Revoked templates of his campus (DR-04, Cơ sở áp dụng BR-38.9) with the status of
 *  his campus. Both have a second tab "Yêu cầu sửa đổi" (CR-018, DR-50): requests nested under their template, the
 *  number on the tab = templates with a request waiting, as a pill. Campus HR: the cycle selector at the top right is the
 *  main filter (decision 0022 B3), the status of his campus is the one of that cycle. Corporate HR: no cycle selector, the
 *  bản gốc has no cycle (decision 0024 B2). Number cards Tất cả / Academic / Non-Academic filter the list (0024 B3). A
 *  Campus HR sees a notice while people of his campus wait for a template to be Applied (decision 0023 B2). */
export default function TemplateList() {
  const [cycle, setCycle] = useCycleParam()
  const list = useTemplates(cycle)
  const shownCycle = list.data?.cycle ?? ''
  const [cat, setCat] = useState('')
  const qc = useQueryClient()
  const [q, setQ] = useState('')
  const [status, setStatus] = useState('')
  const [des, setDes] = useState('')
  const [drawer, setDrawer] = useState<TemplateDrawerOpen>(null)
  const [toDelete, setToDelete] = useState<TemplateRow | null>(null)
  const all = useMemo(() => list.data?.rows ?? [], [list.data])
  const campusView = !!list.data && !list.data.can_create
  const [params, setParams] = useSearchParams()
  const tab = params.get('tab') === 'requests' ? 'requests' : 'templates'    // on the URL: ← from a request comes back here
  const setTab = (v: string) => setParams(v === 'requests' ? { tab: 'requests' } : {}, { replace: true })
  const reqs = useCampusRequests(!!list.data, shownCycle)
  const waiting = reqs.data?.waiting_templates ?? 0
  const waitingPeople = list.data?.waiting ?? []          // Campus HR: people not given yet, by template (decision 0023 B2)
  const designations = [...new Set(all.flatMap((t) => t.designation_codes))].sort()
  const [campus, setCampus] = useState('')
  const campuses = [...new Set(all.flatMap((t) => t.applicable_campus_codes))].sort()
  const stamp = useStampFilter(all)
  const fields: FilterField[] = [
    { key: 'des', label: 'Chức danh', value: des, onChange: setDes, options: [ALL, ...designations.map((d) => ({ value: d, label: d }))] },
    ...(campusView ? [] : [{ key: 'campus', label: 'Cơ sở áp dụng', value: campus, onChange: setCampus, options: [ALL, ...campuses.map((c) => ({ value: c, label: c }))] }]),
    ...stamp.fields,
  ]
  const found = useMemo(() => {
    const s = fold(q.trim())
    return all.filter((t) => (!s || fold(`${t.template_code} ${t.template_name} ${t.designations.join(' ')}`).includes(s)) && (!des || t.designation_codes.includes(des))
      && (!campus || t.applicable_campus_codes.includes(campus)) && stamp.match(t))
  }, [all, q, des, campus, stamp.key]) // eslint-disable-line react-hooks/exhaustive-deps
  const inCat = found.filter((t) => !cat || t.categories.includes(cat))
  const counts = categoryCounts(found, (t) => t.categories)
  const bare = found.filter((t) => !t.categories.length).length          // e.g. TPL-DRAFT, no designation yet
  const cards = [
    { value: '', label: 'Tất cả template', count: counts.all, hint: bare ? `${bare} template chưa có chức danh` : 'mọi nhóm chức danh' },
    ...CATEGORIES.map((c) => ({ value: c, label: c, count: counts[c], hint: `template có chức danh ${c}` })),
  ]
  const rows = inCat.filter((t) => !status || t.status === status)
  const tabs = statusTabs(inCat, campusView ? STATES['Campus Template'] : STATES.Template, (t) => t.status)
  const panel = (
    <ListPanel
      tabs={list.isSuccess && <StatusTabs label="Lọc theo status" items={tabs} value={status} onChange={setStatus} />}
      toolbar={<FilterBar fields={fields} onReset={() => { setDes(''); setCampus(''); stamp.reset() }}
        search={<SearchBox value={q} onChange={setQ} label="Tìm template" placeholder="Tìm mã, tên template hoặc chức danh…" />}
        aside={list.data?.can_create && <Button onClick={() => setDrawer({ mode: 'new' })}><FilePlus2 className="size-4" />Tạo template</Button>} />}>
      {waitingPeople.length > 0 && (
        <PanelNote>
          <p role="status" className="flex items-start gap-2 text-sm text-amber-800 dark:text-amber-300">
            <TriangleAlert aria-hidden className="mt-0.5 size-4 shrink-0" />
            <span>
              Còn {waitingPeople.reduce((n, w) => n + w.count, 0)} nhân viên chưa được giao mục tiêu {shownCycle} vì template chưa Apply:{' '}
              {waitingPeople.map((w) => `${w.template_code} (${w.count})`).join(', ')}. Bấm Apply ở template đó; lần Apply đầu được tới hết ngày đóng Mid-Year.
            </span>
          </p>
        </PanelNote>
      )}
      {list.isError && <PanelNote><p className="text-sm text-destructive">Không tải được danh sách template: {errorText(list.error)}</p></PanelNote>}
      {list.isLoading && <PanelNote><div className="space-y-2">{[0, 1, 2, 3].map((i) => <Skeleton key={i} className="h-12 w-full" />)}</div></PanelNote>}
      {list.isSuccess && (rows.length === 0
        ? <EmptyState bare icon={SearchX} title="Không có template nào khớp"
            text={all.length ? 'Thử đổi tab status, bỏ bớt bộ lọc hoặc đổi từ khóa tìm.' : 'Corporate HR chưa publish template nào; template Draft chưa hiện với campus.'} />
        : <TemplateTable rows={rows} campusView={campusView} cycle={shownCycle} resetKey={`${shownCycle}|${cat}|${status}|${q}|${des}|${campus}|${stamp.key}`}
            onEdit={(t) => setDrawer({ mode: 'edit', code: t.template_code })} onDelete={setToDelete} />)}
    </ListPanel>
  )
  const remove = async () => {
    if (!toDelete) return
    const { error } = await deleteTemplate(toDelete.template_code, toDelete.revision)
    if (error) toast.error(errorText(error))
    else toast.success(`Đã xóa ${toDelete.template_code}`)
    setToDelete(null)
    qc.invalidateQueries({ queryKey: ['templates'] })
  }
  return (
    <div className="space-y-5">
      <PageHeader title="Designation Based Template Library"
        count={list.isSuccess ? (tab === 'requests' ? `${reqs.data?.groups.length ?? 0} template có yêu cầu` : `${rows.length} template`) : undefined}
        description={campusView ? `Template áp cho campus bạn và status của campus bạn trong ${shownCycle || 'chu kỳ'}.` : 'Template bản gốc, mỗi template áp cho các campus ở Cơ sở áp dụng.'}
        actions={list.data && <CycleSelect cycles={list.data.cycles} value={shownCycle} onChange={(v) => { setCycle(v); setStatus('') }} />} />
      {!list.isSuccess ? panel : (
        <Tabs value={tab} onValueChange={setTab}>
          <TabsList>
            <TabsTrigger value="templates">Template</TabsTrigger>
            <TabsTrigger value="requests" className="gap-2"
              title={`${waiting} template đang có yêu cầu chờ duyệt`}>Yêu cầu sửa đổi<WaitingPill n={waiting} /></TabsTrigger>
          </TabsList>
          <TabsContent value="templates" className="space-y-3 pt-3">
            <FilterCards label="Lọc theo nhóm chức danh" items={cards} value={cat} onChange={(v) => { setCat(v); setStatus('') }} />
            {panel}
          </TabsContent>
          <TabsContent value="requests" className="pt-3">
            <RequestGroups groups={reqs.data?.groups} loading={reqs.isLoading} error={reqs.error} corporate={!campusView} />
          </TabsContent>
        </Tabs>
      )}
      <TemplateDrawer open={drawer} onClose={() => setDrawer(null)} />
      <ConfirmDelete open={!!toDelete} onClose={() => setToDelete(null)} onConfirm={remove} confirm="Xóa template" title={`Xóa ${toDelete?.template_code ?? ''}?`}
        text={`Template, các dòng KRA - KPI, rubric, các version và status của campus bị xóa hẳn; mã không cấp lại. Chỉ xóa được Draft, hoặc Revoked chưa có nhân viên nào Submit goal (BR-38.7).${toDelete?.delete_note ? ` ${toDelete.delete_note}` : ''}`} />
    </div>
  )
}
