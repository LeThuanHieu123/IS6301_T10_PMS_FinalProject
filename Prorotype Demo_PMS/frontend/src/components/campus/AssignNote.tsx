import type { AssignPreview } from '@/data/goals'
import { fmt } from '@/lib/format'

function People({ title, people }: { title: string; people: AssignPreview['multiple'] }) {
  if (!people.length) return null
  return (
    <div>
      <div className="font-medium">{title}: {people.length} nhân viên</div>
      <ul className="mt-1 space-y-1 text-muted-foreground">
        {people.map((p) => <li key={p.emp_code}><span className="font-mono">{p.emp_code}</span> {p.name}: {p.note}</li>)}
      </ul>
    </div>
  )
}

/** Inside the Apply confirm box of 2.2 (Apply Template Library to Employee, SP2 → SP3; decision 0022 B1): what the system
 *  will do to the goal sheets of the campus, worked out by the backend without saving: goal sheets per template, Exception
 *  "trùng template" (Campus HR picks one at menu 3) and "chưa có template" (Corporate HR and Campus HR are told), people
 *  waiting for another template to be Applied, the reminder deadline. */
export default function AssignNote({ p }: { p: AssignPreview | null | undefined }) {
  if (!p) return null
  if (p.blocked) return <p className="text-sm text-muted-foreground">Chưa giao mục tiêu: {p.blocked}</p>
  return (
    <div className="space-y-3 text-sm">
      <div>
        <div className="font-medium">Hệ thống giao goal sheet {p.cycle}: {p.assign_total} nhân viên{p.resolved ? ` (gồm ${p.resolved} goal sheet Exception nay đã đủ điều kiện)` : ''}</div>
        {p.assign.length > 0 && <p className="mt-1 text-muted-foreground">{p.assign.map((a) => `${a.template_code}: ${a.count}`).join(' · ')}</p>}
        {p.assign_total > 0 && p.goal_due && <p className="mt-1 text-muted-foreground">Hạn nộp mục tiêu: {fmt(p.goal_due)}</p>}
      </div>
      <People title="Trùng template (Campus HR giao lại ở menu 3)" people={p.multiple} />
      <People title="Chưa có template (báo Corporate HR và Campus HR)" people={p.no_template} />
      {p.not_applied > 0 && <div className="text-muted-foreground">Chờ campus Apply template khác: {p.not_applied} nhân viên (chưa giao)</div>}
    </div>
  )
}
