import type { ReactNode } from 'react'
import { initials } from '@/lib/format'
import { Avatar, AvatarFallback } from '@/components/ui/avatar'

/** A person in a table (CR-008 round 5): initials avatar, full name, one quiet line under it (code or username).
 *  Every list of people in PMS (7.2, 8.3, goal sheets, appraisals) uses this cell. */
export default function PersonCell({ name, sub }: { name: string; sub?: ReactNode }) {
  return (
    <div className="flex min-w-0 items-center gap-2.5">
      <Avatar aria-hidden><AvatarFallback className="bg-secondary text-xs font-semibold text-secondary-foreground">{initials(name)}</AvatarFallback></Avatar>
      <div className="min-w-0 leading-tight">
        <div className="font-medium">{name}</div>
        {sub && <div className="mt-0.5 text-xs text-muted-foreground">{sub}</div>}
      </div>
    </div>
  )
}
