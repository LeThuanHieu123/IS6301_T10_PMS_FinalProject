import { ChevronRight, CircleCheck } from 'lucide-react'
import { Link } from 'react-router'
import ChartFrame from '@/components/dashboard/ChartFrame'
import CountBadge from '@/components/ds/CountBadge'
import type { DashboardTab } from '@/data/dashboard'
import { FOCUS_RING } from '@/lib/focus'

/** "Việc cần làm" of an Overview tab: one line per task with its count badge, opening the menu where it is done. Only tasks
 *  with a count reach here (the backend drops the zeros); none left = a calm "nothing waiting" line. */
export default function TaskList({ tasks, year, className }: { tasks: DashboardTab['tasks']; year: number; className?: string }) {
  return (
    <ChartFrame title="Việc cần làm" className={className}>
      {tasks.length ? (
        <ul className="-my-1 divide-y">
          {tasks.map((t) => (
            <li key={t.label}>
              <Link to={t.path.startsWith('/dashboard') ? `${t.path}?year=${year}` : t.path}
                className={`flex items-center gap-3 rounded-md py-3 text-sm hover:text-primary ${FOCUS_RING}`}>
                <span className="flex-1">{t.label}</span>
                <CountBadge n={t.count} />
                <ChevronRight aria-hidden className="size-4 text-muted-foreground" />
              </Link>
            </li>
          ))}
        </ul>
      ) : (
        <p className="flex items-center gap-2 text-sm text-muted-foreground">
          <CircleCheck aria-hidden className="size-4 text-brand" />Không có việc đang chờ bạn.
        </p>
      )}
    </ChartFrame>
  )
}
