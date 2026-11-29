import { useState } from 'react'
import { ChevronDown, ChevronRight } from 'lucide-react'
import type { ChangeMark } from '@/data/campus'
import { FOCUS_RING } from '@/lib/focus'

/** Marks of an item a campus request changes (CR-018, decision 0018 B4). Colour: tertiary indigo of the palette, the
 *  one colour that is neither an action / selection (rose), the brand (emerald) nor a status tone (amber = Waiting
 *  Approval); text always says it too ("Có thay đổi"), so colour is never the only signal. */
export const CHANGED_FRAME = 'border-tertiary/60 border-l-4 ring-1 ring-tertiary/20'

export function ChangeChip({ label = 'Có thay đổi' }: { label?: string }) {
  return <span className="inline-flex h-6 shrink-0 items-center rounded-full bg-tertiary/10 px-2 text-xs font-medium whitespace-nowrap text-tertiary">{label}</span>
}

/** Dot on a tab that holds changes (like "Edited" of the sample UI). */
export function ChangeDot() {
  return <span title="Có thay đổi" className="inline-flex items-center"><span aria-hidden className="size-2 rounded-full bg-tertiary" /><span className="sr-only">(có thay đổi)</span></span>
}

/** New above, Old under it (folds), the note of the line and the reject reason of that line if any (BR-11.1). */
export default function ChangeNote({ change, removed = false }: { change: ChangeMark; removed?: boolean }) {
  const [showOld, setShowOld] = useState(true)
  const Chevron = showOld ? ChevronDown : ChevronRight
  return (
    <div className="space-y-2 rounded-lg bg-tertiary/5 p-3 text-sm">
      <div className="flex flex-wrap items-center gap-2">
        <ChangeChip label={removed ? 'Bỏ' : 'Có thay đổi'} />
        <span className="font-medium">{change.item}</span>
        {change.note && <span className="text-muted-foreground">· {change.note}</span>}
      </div>
      <div>
        <div className="text-xs font-semibold text-tertiary">New (đề xuất)</div>
        <div className="text-value">{change.new ?? '—'}</div>
      </div>
      <div>
        <button type="button" aria-expanded={showOld} onClick={() => setShowOld(!showOld)}
          className={`inline-flex items-center gap-1 rounded-sm text-xs font-semibold text-muted-foreground hover:text-foreground ${FOCUS_RING}`}>
          Old (bản gốc)<Chevron className="size-3.5" aria-hidden />
        </button>
        {showOld && <div className="text-value text-muted-foreground">{change.old ?? '—'}</div>}
      </div>
      {change.reject_reason && <p className="text-destructive">Lý do từ chối dòng này: {change.reject_reason}</p>}
    </div>
  )
}
