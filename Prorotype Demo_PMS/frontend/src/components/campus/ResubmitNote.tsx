import { RefreshCcw } from 'lucide-react'
import type { components } from '@/data/schema'

type Resubmit = components['schemas']['Resubmit']

/** BR-39.5 (INC-5): before the bản đang dùng of a campus changes (Apply, Theo hết, Gửi duyệt, Duyệt), say how many
 *  employees must Submit their goals again and by when; the sentence comes from the backend. Nothing when nobody has a
 *  goal sheet of this template at the campus. Indigo: the colour of "what changes" (decision 0018 B4). */
export default function ResubmitNote({ r }: { r?: Resubmit | null }) {
  if (!r?.text) return null
  return (
    <p role="note" className="flex items-start gap-2 rounded-lg bg-tertiary/5 px-3 py-2 text-sm">
      <RefreshCcw aria-hidden className="mt-0.5 size-4 shrink-0 text-tertiary" />
      <span>{r.text}</span>
    </p>
  )
}
