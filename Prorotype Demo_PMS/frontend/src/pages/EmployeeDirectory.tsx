import { useMemo, useState } from 'react'
import { SearchX } from 'lucide-react'
import { errorText } from '@/data/api'
import { type DirectoryFilter, type DirectoryRow, useDepartments, useDesignations, useDirectory, useOverview } from '@/data/org'
import { fold } from '@/lib/format'
import PageHeader from '@/components/PageHeader'
import DataTable, { type Column } from '@/components/ds/DataTable'
import EmptyState from '@/components/ds/EmptyState'
import FilterBar, { type FilterField } from '@/components/ds/FilterBar'
import ListPanel, { PanelNote } from '@/components/ds/ListPanel'
import PersonCell from '@/components/ds/PersonCell'
import SearchBox from '@/components/ds/SearchBox'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'

const NO_FILTER: Record<string, string> = { org: '', dept: '', designation: '', category: '', status: 'Active' }
const ALL = { value: '', label: 'Tất cả' }

/** Menu 7.2 Employee Directory (template L): read only, source HRMS. Rows follow the backend scope (PM-02).
 *  One status only, Active / Inactive of the employee (spec 7.2; decision 0009 P3); the status filter and column exist
 *  only for users who may see people who left (can_see_inactive, DR-37). Filters: standard section 7 (FilterBar). */
export default function EmployeeDirectory() {
  const [f, setF] = useState(NO_FILTER)
  const [q, setQ] = useState('')
  const filter: DirectoryFilter = {
    org: f.org || undefined, dept: f.dept || undefined, designation: f.designation || undefined, category: f.category || undefined,
    status: (f.status as DirectoryFilter['status']) || 'Active',
  }
  const dir = useDirectory(filter)
  const units = useOverview().data?.units.filter((u) => u.allowed_actions.includes('show_details')) ?? []
  const depts = useDepartments().data ?? []
  const des = useDesignations().data ?? []
  const set = (k: string) => (v: string) => setF((prev) => ({ ...prev, [k]: v }))
  const seeInactive = dir.data?.can_see_inactive ?? false
  const fields: FilterField[] = [
    { key: 'org', label: 'Đơn vị', value: f.org, onChange: set('org'),
      options: [{ value: '', label: 'Tất cả trong phạm vi' }, ...units.map((u) => ({ value: u.org_code, label: `${u.org_code} · ${u.org_name}` }))] },
    { key: 'dept', label: 'Department', value: f.dept, onChange: set('dept'), options: [ALL, ...depts.map((d) => ({ value: d.dept_code, label: d.dept_name }))] },
    { key: 'designation', label: 'Designation', value: f.designation, onChange: set('designation'), options: [ALL, ...des.map((d) => ({ value: d.designation_code, label: d.name_en }))] },
    { key: 'category', label: 'Category', value: f.category, onChange: set('category'),
      options: [ALL, { value: 'Academic', label: 'Academic' }, { value: 'Non-Academic', label: 'Non-Academic' }] },
    ...(seeInactive ? [{ key: 'status', label: 'Trạng thái', value: f.status, resetTo: 'Active', onChange: set('status'),
      options: [{ value: 'Active', label: 'Active' }, { value: 'Inactive', label: 'Inactive (đã nghỉ)' }, { value: 'all', label: 'Tất cả' }] }] : []),
  ]
  const rows = useMemo(() => {
    const s = fold(q.trim())                                     // "ngoc" finds Tạ Bảo Ngọc
    const all = dir.data?.rows ?? []
    return s ? all.filter((r) => fold(`${r.full_name} ${r.emp_code}`).includes(s)) : all
  }, [dir.data, q])

  const person = (x: { full_name?: string | null; emp_code?: string | null; label?: string | null } | null | undefined) => {
    const text = x?.label ?? x?.full_name
    return text ? <span title={x?.emp_code ?? undefined}>{text}</span> : <span className="text-muted-foreground">—</span>
  }
  const columns: Column<DirectoryRow>[] = [
    { key: 'person', header: 'Nhân viên', cell: (r) => <PersonCell name={r.full_name} sub={<span className="font-mono">{r.emp_code}</span>} /> },
    { key: 'org', header: 'Đơn vị', width: '5rem', cell: (r) => r.org_code },
    { key: 'dept', header: 'Department', width: '9rem', wrap: true, cell: (r) => r.dept_name },
    { key: 'des', header: 'Designation', width: '10rem', wrap: true, cell: (r) => r.designation },
    { key: 'l1', header: 'Reports To (L1)', width: '10rem', cell: (r) => person(r.reports_to) },
    { key: 'fm', header: 'Functional manager', width: '10rem', cell: (r) => person(r.functional_manager) },
    { key: 'backup', header: 'Backup', width: '10rem', cell: (r) => person(r.backup) },
    ...(seeInactive ? [{ key: 'status', header: 'Trạng thái', width: '8rem', cell: (r: DirectoryRow) => <StatusBadge status={r.status} /> }] : []),
  ]
  return (
    <div className="space-y-5">
      <PageHeader title="Employee Directory" count={dir.isSuccess ? `${rows.length} nhân viên` : undefined}
        description="Nguồn: HRMS. Màn hình chỉ xem; thay đổi hồ sơ làm ở HRMS." />
      <ListPanel toolbar={<FilterBar fields={fields} onReset={() => setF(NO_FILTER)}
        search={<SearchBox value={q} onChange={setQ} label="Tìm nhân viên" placeholder="Tìm theo tên hoặc mã nhân viên" />} />}>
        {dir.isError && <PanelNote><p className="text-sm text-destructive">{errorText(dir.error)}</p></PanelNote>}
        {dir.isLoading && <PanelNote><div className="space-y-2">{[0, 1, 2, 3, 4, 5].map((i) => <Skeleton key={i} className="h-12 w-full" />)}</div></PanelNote>}
        {dir.isSuccess && rows.length === 0 && (
          <EmptyState bare icon={SearchX} title="Không có nhân viên nào khớp" text="Thử bỏ bớt bộ lọc hoặc đổi từ khóa tìm."
            action={<Button variant="outline" size="sm" onClick={() => { setF(NO_FILTER); setQ('') }}>Xóa bộ lọc và ô tìm</Button>} />
        )}
        {rows.length > 0 && <DataTable label="Danh sách nhân viên" rows={rows} columns={columns} rowKey={(r) => r.emp_code} resetKey={`${q}|${JSON.stringify(f)}`} />}
      </ListPanel>
    </div>
  )
}
