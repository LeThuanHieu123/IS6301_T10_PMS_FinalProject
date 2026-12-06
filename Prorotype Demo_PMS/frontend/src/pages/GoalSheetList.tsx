import { useMemo, useState } from 'react'
import { Link } from 'react-router'
import { SearchX, UserRoundCog } from 'lucide-react'
import { errorText } from '@/data/api'
import { type GoalRow, useGoalSheets } from '@/data/goals'
import { CATEGORIES, categoryCounts } from '@/lib/categories'
import { fold } from '@/lib/format'
import { FOCUS_RING } from '@/lib/focus'
import { useCampusParam, useCycleParam, withCycle } from '@/lib/useCycleParam'
import { useStampFilter } from '@/lib/useStampFilter'
import { statusLabel } from '@/lib/status'
import { STATES } from '@/lib/status.generated'
import CountBadge from '@/components/ds/CountBadge'
import CycleSelect from '@/components/ds/CycleSelect'
import EmptyState from '@/components/ds/EmptyState'
import FilterBar, { type FilterField } from '@/components/ds/FilterBar'
import FilterCards, { type FilterCard } from '@/components/ds/FilterCards'
import HeaderSelect from '@/components/ds/HeaderSelect'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import SearchBox from '@/components/ds/SearchBox'
import StatusTabs from '@/components/ds/StatusTabs'
import BulkReassignDrawer from '@/components/goal/BulkReassignDrawer'
import GoalTable, { canPick } from '@/components/goal/GoalTable'
import ExtendDrawer from '@/components/yearend/ExtendDrawer'
import ReassignDrawer from '@/components/goal/ReassignDrawer'
import PageHeader from '@/components/PageHeader'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'

const ALL = { value: '', label: 'Tất cả' }
const RESULTS = ['Đã giao', 'Chưa giao', 'Không được giao', 'Chưa có template', 'Trùng template']
const opts = (xs: string[]) => [ALL, ...xs.map((x) => ({ value: x, label: x }))]
const statusOpts = (xs: string[]) => [ALL, ...xs.map((x) => ({ value: x, label: statusLabel(x) }))]

/** The number cards (decision 0022 B3, 0024 B3, B4): "Không được giao" only when someone is (after the Mid-Year close). */
function cards(rows: GoalRow[]): FilterCard[] {
  const n = (card: string) => rows.filter((r) => r.card === card).length
  const lost = n('not_given')
  const out: FilterCard[] = [
    { value: '', label: 'Tất cả nhân viên', count: rows.length,
      hint: lost ? `đủ điều kiện trong chu kỳ, kể cả ${lost} nhân viên không được giao` : 'đủ điều kiện nhận mục tiêu trong chu kỳ' },
    { value: 'pending', label: 'Chưa giao - Trùng', count: n('pending'), hint: 'chưa giao, trùng template, chưa có template' },
    { value: 'assigned', label: 'Assigned', count: n('assigned'), hint: 'đã giao, chờ nhân viên nộp' },
    { value: 'submitted', label: 'Đã nộp mục tiêu', count: n('submitted'), hint: 'Goal Submitted trở đi' },
  ]
  return lost ? [...out, { value: 'not_given', label: 'Không được giao', count: lost, tone: 'danger', hint: 'tới sau ngày đóng Mid-Year chưa có goal sheet' }] : out
}

/** Menu 3 Employee Goal Setting (brief INC-05 screen 1; decision 0022 B1, B3; 0024 B1 - B5): the employees of the chosen
 *  cycle in the reader's scope (DR-36), people not given yet included, the reader's own goal sheet first. Goals are given
 *  when the campus presses Apply at menu 2.2; here HR looks and gives again the rows "trùng template", one by one (⋮) or
 *  several at once (☐ + "Giao lại template"). Top right: campus selector (Corporate HR) and cycle selector; number cards
 *  that filter; one row of tabs Academic / Non-Academic in the panel; status and the rest in Bộ lọc. A cycle of an earlier
 *  year is read only (decision 0009 F3). */
export default function GoalSheetList() {
  const [cycle, setCycle] = useCycleParam()
  const [campus, setCampus] = useCampusParam()
  const list = useGoalSheets(cycle)
  const [card, setCard] = useState('')
  const [cat, setCat] = useState('')
  const [q, setQ] = useState('')
  const [status, setStatus] = useState('')
  const [result, setResult] = useState('')
  const [org, setOrg] = useState('')
  const [tpl, setTpl] = useState('')
  const [rel, setRel] = useState('')
  const [reassign, setReassign] = useState<string | null>(null)
  const [extend, setExtend] = useState<string | null>(null)
  const [selected, setSelected] = useState<Set<string>>(new Set())
  const [bulk, setBulk] = useState(false)
  const d = list.data
  const campuses = d?.campuses ?? []
  const all = useMemo(() => (d?.rows ?? []).filter((r) => !campus || !campuses.length || r.org_code === campus), [d, campus]) // eslint-disable-line react-hooks/exhaustive-deps
  const shownCycle = d?.cycle ?? ''
  const stamp = useStampFilter(all)
  const orgs = [...new Set(all.map((r) => r.org_code))].sort()
  const tpls = [...new Set(all.flatMap((r) => (r.template_code ? [r.template_code] : [])))].sort()
  const statuses = STATES['Goal Sheet'].filter((s) => all.some((r) => r.status === s))
  const team = !!d && d.relations.some((r) => r !== 'Của tôi')           // HR or L1: more than his own goal sheet
  const fields: FilterField[] = [
    ...(statuses.length ? [{ key: 'status', label: 'Status', value: status, onChange: setStatus, options: statusOpts(statuses) }] : []),
    { key: 'result', label: 'Kết quả giao', value: result, onChange: setResult, options: opts(RESULTS) },
    ...(!campuses.length && orgs.length > 1 ? [{ key: 'org', label: 'Campus', value: org, onChange: setOrg, options: opts(orgs) }] : []),
    { key: 'tpl', label: 'Template', value: tpl, onChange: setTpl, options: opts(tpls) },
    ...((d?.relations.length ?? 0) > 1 ? [{ key: 'rel', label: 'Quan hệ', value: rel, onChange: setRel, options: opts(d?.relations ?? []) }] : []),
    ...stamp.fields,
  ]
  const found = useMemo(() => {
    const s = fold(q.trim())
    return all.filter((r: GoalRow) => (!s || fold(`${r.full_name} ${r.emp_code} ${r.goal_sheet_id ?? ''}`).includes(s))
      && (!status || r.status === status) && (!result || r.assign_result === result) && (!org || r.org_code === org)
      && (!tpl || r.template_code === tpl) && (!rel || r.relation === rel) && stamp.match(r))
  }, [all, q, status, result, org, tpl, rel, stamp.key]) // eslint-disable-line react-hooks/exhaustive-deps
  const inCard = found.filter((r) => !card || r.card === card)
  const rows = inCard.filter((r) => !cat || r.category === cat)
  const counts = categoryCounts(inCard, (r) => [r.category])
  const tabs = [{ value: '', label: 'Tất cả', count: counts.all }, ...CATEGORIES.map((c) => ({ value: c, label: c, count: counts[c] }))]
  const picked = rows.filter((r) => canPick(r) && selected.has(r.goal_sheet_id ?? ''))
  const waiting = all.filter((r) => r.assign_result === 'Chưa giao').length     // Apply still possible ("Không được giao": past 31/07)
  const select = (ids: string[], on: boolean) => setSelected((s) => {
    const next = new Set(s)
    ids.forEach((id) => (on ? next.add(id) : next.delete(id)))
    return next
  })
  const changeCycle = (v: string) => { setCycle(v); setCard(''); setSelected(new Set()) }
  const changeCampus = (v: string) => { setCampus(v); setCard(''); setSelected(new Set()) }
  const picking = all.some(canPick)                                   // the reader has rows "trùng template" to give again
  const bulkButton = picking && (
    <Button disabled={!picked.length} title={picked.length ? undefined : 'Chọn các dòng trùng template ở cột đầu'} onClick={() => setBulk(true)}>
      <UserRoundCog className="size-4" />Giao lại template{picked.length > 0 && <CountBadge n={picked.length} />}
    </Button>
  )
  const scope = `${campus && campuses.length ? `${campus} ` : ''}của ${shownCycle || 'chu kỳ'}`      // "Nhân viên C02 của CYC-2026"
  return (
    <div className="space-y-5">
      <PageHeader title="Employee Goal Setting" count={list.isSuccess ? `${rows.length} nhân viên` : undefined}
        description={team
          ? `Nhân viên ${scope} trong phạm vi của bạn. Goal sheet được giao khi campus bấm Apply ở menu 2.2; ở đây xem và giao lại các dòng trùng template.`
          : 'Goal sheet của bạn theo chu kỳ; mỗi goal sheet là bản chụp template lúc giao.'}
        actions={d && (
          <>
            <HeaderSelect label="Campus" options={campuses} value={campus} onChange={changeCampus} all="Tất cả campus" show={(o) => `${o.code} · ${o.name}`} />
            <CycleSelect cycles={d.cycles} value={shownCycle} onChange={changeCycle} />
          </>
        )} />
      {list.isSuccess && team && <FilterCards label="Lọc theo kết quả giao và nộp mục tiêu" items={cards(found)} value={card} onChange={setCard} />}
      <ListPanel
        tabs={list.isSuccess && team && all.length > 0 && <StatusTabs label="Nhóm chức danh" items={tabs} value={cat} onChange={setCat} />}
        toolbar={<FilterBar fields={fields} onReset={() => { setStatus(''); setResult(''); setOrg(''); setTpl(''); setRel(''); stamp.reset() }}
          search={<SearchBox value={q} onChange={setQ} label="Tìm nhân viên" placeholder="Tìm tên, mã nhân viên hoặc mã goal sheet…" />}
          aside={bulkButton} />}>
        {team && waiting > 0 && (
          <PanelNote>
            <p className="text-sm text-muted-foreground">
              {waiting} nhân viên chưa được giao: template của họ ở campus chưa Apply trong {shownCycle}. Campus HR bấm Apply ở{' '}
              <Link to={withCycle('/library/templates', shownCycle)} className={`rounded-sm font-medium text-primary underline-offset-4 hover:underline ${FOCUS_RING}`}>menu 2.2</Link>,
              hệ thống giao ngay.
            </p>
          </PanelNote>
        )}
        {list.isError && <PanelNote><p className="text-sm text-destructive">Không tải được danh sách: {errorText(list.error)}</p></PanelNote>}
        {list.isLoading && <PanelNote><div className="space-y-2">{[0, 1, 2, 3].map((i) => <Skeleton key={i} className="h-12 w-full" />)}</div></PanelNote>}
        {list.isSuccess && (rows.length === 0
          ? <EmptyState bare icon={SearchX} title={all.length ? 'Không có dòng nào khớp' : 'Chưa có goal sheet nào trong chu kỳ này'}
              text={all.length ? 'Thử bỏ chọn thẻ, đổi tab, bỏ bớt bộ lọc hoặc đổi từ khóa tìm.' : 'Goal sheet được giao khi Campus HR bấm Apply template ở menu 2.2.'} />
          : <GoalTable rows={rows} onReassign={(r) => setReassign(r.goal_sheet_id)} onExtend={(r) => setExtend(r.goal_sheet_id)} picking={picking} selected={selected} onSelect={select}
              resetKey={`${shownCycle}|${campus}|${card}|${cat}|${q}|${status}|${result}|${org}|${tpl}|${rel}|${stamp.key}`} />)}
      </ListPanel>
      <ReassignDrawer id={reassign} onClose={() => setReassign(null)} />
      <ExtendDrawer id={extend} onClose={() => setExtend(null)} />
      <BulkReassignDrawer rows={picked} open={bulk} onClose={() => setBulk(false)} onDone={() => { setBulk(false); setSelected(new Set()) }} />
    </div>
  )
}
