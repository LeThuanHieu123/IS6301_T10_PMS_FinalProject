import { useMemo, useState } from 'react'
import { Link, useNavigate } from 'react-router'
import { SearchX, TriangleAlert } from 'lucide-react'
import { errorText } from '@/data/api'
import { type TeamRow, useTeamReview } from '@/data/midyear'
import { fold } from '@/lib/format'
import { FOCUS_RING } from '@/lib/focus'
import { fmtAt } from '@/lib/stamps'
import { useCycleParam, withCycle } from '@/lib/useCycleParam'
import { useStampFilter } from '@/lib/useStampFilter'
import { statusLabel } from '@/lib/status'
import { STATES } from '@/lib/status.generated'
import CountBadge from '@/components/ds/CountBadge'
import CycleSelect from '@/components/ds/CycleSelect'
import DataTable, { type Column } from '@/components/ds/DataTable'
import EmptyState from '@/components/ds/EmptyState'
import FilterBar, { type FilterField } from '@/components/ds/FilterBar'
import FilterCards, { type FilterCard } from '@/components/ds/FilterCards'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import RowActions from '@/components/ds/RowActions'
import SearchBox from '@/components/ds/SearchBox'
import { stampColumns } from '@/components/ds/Stamps'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Skeleton } from '@/components/ui/skeleton'

const link = (id: string, cycle: string) => withCycle(`/team-review/${id}`, cycle)
const day = (iso: string | null | undefined) => (iso ? <span className="tabular-nums">{fmtAt(iso).slice(0, 10)}</span> : <span className="text-muted-foreground">—</span>)

function cards(rows: TeamRow[], round: string): FilterCard[] {
  const n = (c: string) => rows.filter((r) => r.card === c).length
  if (round === 'YE') {                                  // Year-End steps once the cycle reached Year-End (INC-7b)
    const missing = n('missing')
    const out: FilterCard[] = [
      { value: '', label: 'Tất cả', count: rows.length, hint: 'nhân viên bạn đánh giá trong chu kỳ' },
      { value: 'waiting_self', label: 'Chờ tự đánh giá', count: n('waiting_self'), hint: 'nhân viên chưa Submit Year-End' },
      { value: 'waiting_me', label: 'Chờ tôi đánh giá', count: n('waiting_me'), hint: 'đã tự đánh giá hoặc bị tính 5B, chờ L1' },
      { value: 'done', label: 'Đã đánh giá', count: n('done'), hint: 'L1 đã Submit, đã có điểm trước chuẩn hóa' },
    ]
    return missing ? [...out, { value: 'missing', label: 'Thiếu L1 rating', count: missing, tone: 'danger', hint: 'quá hạn đánh giá tối đa' }] : out
  }
  const flagged = n('incomplete')
  const out: FilterCard[] = [
    { value: '', label: 'Tất cả', count: rows.length, hint: 'nhân viên bạn đánh giá trong chu kỳ' },
    { value: 'waiting_self', label: 'Chờ tự đánh giá', count: n('waiting_self'), hint: 'nhân viên chưa Submit Mid-Year' },
    { value: 'waiting_me', label: 'Chờ tôi đánh giá', count: n('waiting_me'), hint: 'đã tự đánh giá, chờ L1 đánh giá' },
    { value: 'done', label: 'Đã đánh giá', count: n('done'), hint: 'L1 đã Submit rating Mid-Year' },
  ]
  return flagged ? [...out, { value: 'incomplete', label: 'Mid-Year chưa hoàn tất', count: flagged, tone: 'danger', hint: 'hết ngày đóng còn thiếu một bên' }] : out
}

/** Menu 5 Team Appraisal Review (brief INC-06 screen 2; Menu_Structure dòng 5): the people the reader rates in the chosen
 *  cycle (direct reports; those of an L1 who left that he backs up, with "Làm thay cho …", BR-45.2). Cards that filter,
 *  search and Bộ lọc, the table in CR-016 order; a row opens the goal sheet (tabs Mid-Year / Year-End). Once the cycle reached
 *  Year-End the cards and dates follow the Year-End steps (round YE, brief INC-07 "INC-7b"). */
export default function TeamReview() {
  const navigate = useNavigate()
  const [cycle, setCycle] = useCycleParam()
  const list = useTeamReview(cycle)
  const [card, setCard] = useState('')
  const [q, setQ] = useState('')
  const [status, setStatus] = useState('')
  const all = list.data?.rows ?? []
  const shown = list.data?.cycle ?? ''
  const round = list.data?.round ?? 'MY'
  const stamp = useStampFilter(all)
  const statuses = STATES['Goal Sheet'].filter((s) => all.some((r) => r.status === s))
  const fields: FilterField[] = [
    { key: 'status', label: 'Status', value: status, onChange: setStatus, options: [{ value: '', label: 'Tất cả' }, ...statuses.map((s) => ({ value: s, label: statusLabel(s) }))] },
    ...stamp.fields,
  ]
  const found = useMemo(() => {
    const s = fold(q.trim())
    return all.filter((r) => (!s || fold(`${r.full_name} ${r.emp_code} ${r.goal_sheet_id}`).includes(s)) && (!status || r.status === status) && stamp.match(r))
  }, [all, q, status, stamp.key]) // eslint-disable-line react-hooks/exhaustive-deps
  const rows = found.filter((r) => !card || r.card === card)
  const columns: Column<TeamRow>[] = [
    { key: 'name', header: 'Nhân viên', width: '14rem', wrap: true, cell: (r) => (
      <>
        <Link to={link(r.goal_sheet_id, shown)} className={`rounded-sm font-medium text-foreground hover:text-primary ${FOCUS_RING}`}>{r.full_name}</Link>
        {r.acting_for && <span className="ml-2 inline-flex h-5 items-center rounded-full bg-tertiary/10 px-2 align-middle text-xs font-medium text-tertiary">Làm thay cho {r.acting_for}</span>}
        <div className="mt-0.5 text-xs text-muted-foreground"><span className="font-mono">{r.emp_code}</span> · {r.designation}</div>
      </>
    ) },
    { key: 'gs', header: 'Goal sheet', width: '8.5rem', cell: (r) => <span className="font-mono text-sm">{r.goal_sheet_id}</span> },
    { key: 'self', header: 'Tự đánh giá', width: '8.5rem', cell: (r) => day(r.self_submitted_at) },
    { key: 'l1', header: 'L1 đánh giá', width: '8rem', cell: (r) => day(r.l1_submitted_at) },
    ...(round === 'MY' ? [{ key: 'talk', header: 'Comment', width: '6rem', align: 'center' as const,
      cell: (r: TeamRow) => (r.comments ? <CountBadge n={r.comments} /> : <span className="text-muted-foreground">—</span>) }] : []),
    ...stampColumns<TeamRow>(),
    { key: 'status', header: 'Status', width: '10rem', cell: (r) => (
      <span className="inline-flex items-center gap-1.5"><StatusBadge entity="Goal Sheet" status={r.status} />
        {r.my_incomplete && <span title="Mid-Year chưa hoàn tất"><TriangleAlert aria-label="Mid-Year chưa hoàn tất" className="size-4 text-destructive" /></span>}</span>
    ) },
  ]
  return (
    <div className="space-y-5">
      <PageHeader title="Team Appraisal Review" count={list.isSuccess ? `${rows.length} nhân viên` : undefined}
        description="Nhân viên bạn đánh giá trong chu kỳ: direct report, và direct report của L1 đã nghỉ việc mà bạn là backup resource."
        actions={list.data && <CycleSelect cycles={list.data.cycles} value={shown} onChange={(v) => { setCycle(v); setCard('') }} />} />
      {list.isSuccess && all.length > 0 && <FilterCards label={`Lọc theo bước ${round === 'YE' ? 'Year-End' : 'Mid-Year'}`} items={cards(found, round)} value={card} onChange={setCard} />}
      <ListPanel toolbar={<FilterBar fields={fields} onReset={() => { setStatus(''); stamp.reset() }}
        search={<SearchBox value={q} onChange={setQ} label="Tìm nhân viên" placeholder="Tìm tên, mã nhân viên hoặc mã goal sheet…" />} />}>
        {list.isError && <PanelNote><p className="text-sm text-destructive">Không tải được danh sách: {errorText(list.error)}</p></PanelNote>}
        {list.isLoading && <PanelNote><div className="space-y-2">{[0, 1, 2].map((i) => <Skeleton key={i} className="h-12 w-full" />)}</div></PanelNote>}
        {list.isSuccess && (rows.length === 0
          ? <EmptyState bare icon={SearchX} title={all.length ? 'Không có dòng nào khớp' : 'Chưa có ai để đánh giá trong chu kỳ này'}
              text={all.length ? 'Thử bỏ chọn thẻ, bỏ bớt bộ lọc hoặc đổi từ khóa tìm.' : 'Danh sách theo Reports To ở HRMS.'} />
          : <DataTable label="Nhân viên bạn đánh giá" rows={rows} columns={columns} rowKey={(r) => r.goal_sheet_id} resetKey={`${shown}|${card}|${q}|${status}|${stamp.key}`}
              onOpen={(r) => navigate(link(r.goal_sheet_id, shown))}
              actions={(r) => <RowActions label={r.goal_sheet_id} detail={link(r.goal_sheet_id, shown)} actions={[]} />} />)}
      </ListPanel>
    </div>
  )
}
