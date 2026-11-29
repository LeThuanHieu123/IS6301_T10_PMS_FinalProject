import { Minus, Plus, UserX, Users } from 'lucide-react'
import type { ChartNode } from '@/data/org'
import { initials } from '@/lib/format'
import { VACANCY_CLASS } from '@/lib/status'
import { Avatar, AvatarFallback } from '@/components/ui/avatar'

type Props = {
  node: ChartNode
  showDept: boolean
  selected: boolean
  dimmed: boolean
  collapsed: boolean
  onPick: () => void
  onToggle: () => void
}

const BADGE = 'absolute -bottom-3 left-3 flex min-h-6 items-center gap-1 rounded-full border bg-card px-2 py-0.5 text-xs text-muted-foreground shadow-xs'

/** One card of the reporting-line chart (CR-002): initials, name, code, designation, number of direct reports.
 *  The number comes from the backend (whole group, BR-30.1), so a department chart may draw fewer cards below;
 *  the fold / unfold button only appears when cards are drawn below.
 *  A vacant L1 position is a dashed card "Vị trí trống · Backup đang làm thay: <tên>" (BR-30.1, DR-38). */
export default function PersonCard({ node, showDept, selected, dimmed, collapsed, onPick, onToggle }: Props) {
  const vacant = node.kind === 'vacancy'
  const reports = node.direct_report_count
  const count = <><Users className="size-3" />{reports} direct report</>
  return (
    <div className={`relative w-64 transition-opacity ${dimmed ? 'opacity-35' : ''}`}>
      <button type="button" onClick={onPick} title={vacant ? node.label ?? '' : `${node.full_name} · ${node.designation}`}
        className={`flex w-full items-center gap-3 rounded-xl border p-3 text-left shadow-xs transition-[border-color,box-shadow] duration-150 hover:border-primary/60 hover:shadow-sm
          ${vacant ? VACANCY_CLASS.card : 'bg-card'} ${selected ? 'ring-2 ring-primary border-primary' : ''}`}>
        <Avatar size="lg">
          {vacant
            ? <AvatarFallback className={VACANCY_CLASS.icon}><UserX className="size-5" /></AvatarFallback>
            : <AvatarFallback className="bg-secondary font-semibold text-secondary-foreground">{initials(node.full_name)}</AvatarFallback>}
        </Avatar>
        <span className="min-w-0 flex-1">
          <span className="flex items-center gap-1.5">
            <span className="truncate text-sm font-semibold">{vacant ? 'Vị trí trống' : node.full_name}</span>
            {!vacant && <span className="shrink-0 rounded bg-muted px-1 font-mono text-xs text-muted-foreground">{node.emp_code}</span>}
          </span>
          <span className="block truncate text-xs text-muted-foreground">{node.designation}{showDept ? ` · ${node.dept_name}` : ''}</span>
          {vacant && node.label && <span className={`block text-xs leading-snug ${VACANCY_CLASS.text}`}>{node.label.replace(/^Vị trí trống · /, '')}</span>}
        </span>
      </button>
      {reports > 0 && (node.children.length > 0
        ? <button type="button" onClick={onToggle} aria-label={collapsed ? 'Mở nhánh' : 'Thu nhánh'} className={`${BADGE} hover:text-foreground`}>
            {count}{collapsed ? <Plus className="size-3" /> : <Minus className="size-3" />}
          </button>
        : <span className={BADGE}>{count}</span>)}
    </div>
  )
}
