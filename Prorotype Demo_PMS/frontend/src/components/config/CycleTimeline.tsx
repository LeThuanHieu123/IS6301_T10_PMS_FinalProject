import { Lock } from 'lucide-react'
import type { Cycle } from '@/data/cycles'
import { MILESTONES } from '@/lib/cycleMilestones'
import { fmt } from '@/lib/format'

type Item = { date: string; label: string; stage: string; note?: string; lock?: boolean }

/** Tab "Mốc thời gian" of 8.2: the cycle as one time line, earliest first, with the adjustment lock date (BR-39.3)
 *  slotted in and a "Hôm nay" mark at the system date. Passed dates are filled Indigo (data colour), coming ones are
 *  hollow; the stage name is printed once where the stage starts. Dates that move the cycle say so (DR-21). */
export default function CycleTimeline({ c, today }: { c: Cycle; today: string }) {
  const items: Item[] = MILESTONES.map((m) => ({ date: c[m.field], label: m.label, stage: m.stage, note: m.moves }))
  if (c.goal_lock_date) {
    items.push({ date: c.goal_lock_date, label: 'Khóa điều chỉnh mục tiêu', stage: 'Giao mục tiêu', lock: true,
      note: `Cửa sổ điều chỉnh tới hết ${fmt(c.last_adjust_date!)}; từ ngày này campus không đổi được bản template đang dùng` })
  }
  items.sort((a, b) => a.date.localeCompare(b.date) || (a.lock ? 1 : -1))
  let shownToday = false
  let lastStage = ''
  return (
    <ol className="relative space-y-0">
      {items.map((it, i) => {
        const passed = it.date <= today
        const todayHere = !shownToday && it.date > today
        if (todayHere) shownToday = true
        const stage = it.stage !== lastStage ? it.stage : ''
        lastStage = it.stage
        return [
          todayHere && (
            <li key={`today-${i}`} className="grid grid-cols-[10rem_1.5rem_1fr] items-center py-1.5">
              <span />
              <span aria-hidden className="mx-auto h-0.5 w-4 rounded-full bg-primary" />
              <span className="text-xs font-semibold text-primary">Hôm nay {fmt(today)}</span>
            </li>
          ),
          <li key={`${it.label}-${i}`} className="grid grid-cols-[10rem_1.5rem_1fr] items-start py-1.5">
            <span className="pt-0.5 text-xs font-semibold text-muted-foreground">{stage}</span>
            <span aria-hidden className="relative flex justify-center pt-1">
              <span className="absolute top-0 -bottom-3 w-px bg-border" />
              {it.lock
                ? <Lock className="relative size-3.5 bg-card text-foreground" />
                : <span className={`relative size-2.5 rounded-full border-2 ${passed ? 'border-tertiary bg-tertiary' : 'border-input bg-card'}`} />}
            </span>
            <div className="min-w-0 text-sm">
              <span className="font-medium tabular-nums">{fmt(it.date)}</span>
              <span className={passed ? 'text-muted-foreground' : ''}> {it.label}</span>
              {it.note && <div className="text-xs text-muted-foreground">{it.note}</div>}
            </div>
          </li>,
        ]
      })}
    </ol>
  )
}
