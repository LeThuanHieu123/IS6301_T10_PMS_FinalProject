import { useMemo, useState } from 'react'
import { errorText } from '@/data/api'
import { useAuth } from '@/data/auth'
import { type ChartNode, type DirectoryRow, type Unit, useDesignations, useDirectory, useOrgChart, useOverview } from '@/data/org'
import { type Layout, loadLayout, saveLayout } from '@/lib/orgLayout'
import Breadcrumb from '@/components/Breadcrumb'
import PageHeader from '@/components/PageHeader'
import DesignationTable from '@/components/org/DesignationTable'
import OrgChart from '@/components/org/OrgChart'
import OrgToolbar, { type View } from '@/components/org/OrgToolbar'
import OrgUnitView from '@/components/org/OrgUnitView'
import PersonPanel from '@/components/org/PersonPanel'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

type Target = { org: string; dept: string | null }

const canOpen = (units: Unit[], org: string, dept: string | null) => {
  const u = units.find((x) => x.org_code === org)
  const d = dept ? u?.departments.find((x) => x.dept_code === dept) : null
  return !!(dept ? d?.allowed_actions : u?.allowed_actions)?.includes('show_details')
}

/** Menu 7.1 Org Structure (template T, redesigned by CR-002): two views (by organisation / by reporting line),
 *  horizontal or vertical layout, Filter, search, breadcrumb, zoom. "Show details" opens a department chart (DR-01);
 *  the org chart follows the PM-02 scope, the overview is for everyone (PM-01); tab Designation as before (DR-32). */
export default function OrgStructure() {
  const { me } = useAuth()
  const overview = useOverview()
  const designations = useDesignations()
  const directory = useDirectory({})
  const units = useMemo(() => overview.data?.units ?? [], [overview.data])
  const [view, setView] = useState<View>('org')
  const [layout, setLayoutState] = useState<Layout>(loadLayout)
  const [target, setTarget] = useState<Target | null>(null)
  const [deptFilter, setDeptFilter] = useState('')
  const [category, setCategory] = useState('')
  const [selected, setSelected] = useState<string | null>(null)
  const [focus, setFocus] = useState<string | null>(null)        // set by search only: bring that card to the centre

  const setLayout = (l: Layout) => { setLayoutState(l); saveLayout(l) }
  const open = (org: string, dept: string | null, who: string | null = null) => { setTarget({ org, dept }); setView('report'); setSelected(who); setFocus(who) }
  const firstTarget = (): Target | null => {
    const mine = units.find((u) => u.org_code === me?.org_code)
    const u = [mine, ...units].find((x) => x && canOpen(units, x.org_code, null))
    return u ? { org: u.org_code, dept: null } : null
  }
  const changeView = (v: View) => {
    if (v === 'report' && !target) setTarget(firstTarget())
    setView(v)
  }
  const unitOf = (org: string) => units.find((u) => u.org_code === org)
  const deptOptions = view === 'org'
    ? [...new Map(units.flatMap((u) => u.departments).map((d) => [d.dept_code, { value: d.dept_code, label: d.dept_name }])).values()]
    : (target ? unitOf(target.org)?.departments ?? [] : []).map((d) => ({ value: d.dept_code, label: d.dept_name, disabled: !d.allowed_actions.includes('show_details') }))
  const people = directory.isSuccess ? directory.data.rows : null

  return (
    <div className="space-y-5">
      <PageHeader title="Org Structure" description="Dữ liệu tổ chức từ HRMS, PMS chỉ xem. Số nhân viên chỉ tính nhân viên đang làm việc (Active)." />
      <Tabs defaultValue="org">
        <TabsList>
          <TabsTrigger value="org">Tổ chức</TabsTrigger>
          {designations.isSuccess && <TabsTrigger value="designation">Designation</TabsTrigger>}
        </TabsList>
        <TabsContent value="org" className="space-y-3 pt-3">
          <OrgToolbar view={view} onView={changeView} layout={layout} onLayout={setLayout}
            depts={deptOptions} dept={view === 'org' ? deptFilter : target?.dept ?? ''}
            onDept={(d) => (view === 'org' ? setDeptFilter(d) : target && open(target.org, d || null))}
            category={category} onCategory={setCategory} people={people}
            onFind={(r: DirectoryRow) => open(r.org_code, r.dept_code, r.emp_code)} />
          <Breadcrumb items={[
            { label: 'Organization Chart', onClick: () => setView('org') },
            ...(view === 'report' && target ? [
              { label: unitOf(target.org)?.org_name ?? target.org, onClick: canOpen(units, target.org, null) ? () => open(target.org, null) : undefined },
              ...(target.dept ? [{ label: unitOf(target.org)?.departments.find((d) => d.dept_code === target.dept)?.dept_name ?? target.dept }] : []),
            ] : []),
          ]} />
          {overview.isError && <p className="text-destructive">{errorText(overview.error)}</p>}
          {view === 'org' && units.length > 0 && <OrgUnitView key={deptFilter} units={units} layout={layout} dept={deptFilter || null} onOpen={(o, d) => open(o, d)} />}
          {view === 'report' && (target
            ? <ReportView key={`${target.org}|${target.dept}`} target={target} layout={layout} selected={selected} focus={focus} onSelect={setSelected}
                category={category} categoryOf={(code) => people?.find((r) => r.emp_code === code)?.category} />
            : <p className="text-sm text-muted-foreground">Bạn chỉ xem được tổng quan tổ chức; org chart theo nhân viên nằm ngoài phạm vi của tài khoản này.</p>)}
        </TabsContent>
        {designations.isSuccess && (
          <TabsContent value="designation" className="space-y-2 pt-3">
            <p className="text-sm text-muted-foreground">Danh mục chức danh từ HRMS. Corporate HR chỉ bật / tắt PMS eligible. Goal sheet đã giao giữ nguyên; cờ chỉ áp dụng cho lần giao mục tiêu sau.</p>
            <DesignationTable rows={designations.data} />
          </TabsContent>
        )}
      </Tabs>
    </div>
  )
}

type ReportProps = {
  target: Target
  layout: Layout
  selected: string | null
  focus: string | null
  onSelect: (k: string | null) => void
  category: string
  categoryOf: (empCode: string) => string | undefined
}

function ReportView({ target, layout, selected, focus, onSelect, category, categoryOf }: ReportProps) {
  const chart = useOrgChart(target.org, target.dept)
  const [picked, setPicked] = useState<ChartNode | null>(null)
  const dimmed = (n: ChartNode) => !!category && n.kind === 'person' && !!n.emp_code && categoryOf(n.emp_code) !== category
  return (
    <div className="space-y-2">
      <p className="text-xs text-muted-foreground">Vẽ theo Reports To. Bấm vào một nhân viên để xem thông tin và backup resource; kéo để di chuyển chart.</p>
      {chart.isError && <p className="text-destructive">{errorText(chart.error)}</p>}
      {chart.data && <OrgChart chart={chart.data} layout={layout} selected={selected} focus={focus} dimmed={dimmed} onPick={(n) => { setPicked(n); onSelect(n.key) }} />}
      <PersonPanel node={picked} onClose={() => setPicked(null)} />
    </div>
  )
}
