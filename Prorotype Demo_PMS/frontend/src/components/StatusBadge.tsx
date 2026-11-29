import { plainStatusTone, statusTone, TONE_CLASS, TONE_DOT } from '@/lib/status'
import type { Entity } from '@/lib/status.generated'

/** Status pill with the one colour table of lib/status.ts: a coloured dot plus the status text (CR-008). Used
 *  everywhere a status shows: table rows, cards, page headers (CR-013, decision 0013 B3 replaced the bare dot).
 *  Without entity: HRMS status (Employee Active / Inactive). */
export default function StatusBadge({ entity, status }: { entity?: Entity; status: string }) {
  const tone = entity ? statusTone(entity, status) : plainStatusTone(status)
  return (
    <span className={`inline-flex h-6 items-center gap-1.5 rounded-full px-2.5 text-xs font-medium whitespace-nowrap ${TONE_CLASS[tone]}`}>
      <span aria-hidden className={`size-1.5 rounded-full ${TONE_DOT[tone]}`} />{status}
    </span>
  )
}
