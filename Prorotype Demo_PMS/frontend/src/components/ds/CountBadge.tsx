import type { LucideIcon } from 'lucide-react'
import { TONE_CLASS } from '@/lib/status'

type Tone = 'plain' | 'active' | 'waiting'

const TONE: Record<Tone, string> = {
  plain: 'bg-muted text-muted-foreground in-data-active:bg-primary/15 in-data-active:text-primary',
  active: 'bg-primary/10 text-primary',
  waiting: TONE_CLASS.warning,
}

type Props = { n?: number; tone?: Tone; title?: string; icon?: LucideIcon; label?: string }

/** Every count next to a tab name or a section title (decision 0019 B4, standard section 6): a small round badge, never
 *  "(5)" in the text. plain: grey, Rose inside the selected tab; active: the selected status tab; waiting: something waits
 *  (tab Yêu cầu sửa đổi). Example: tab "Campus" + 5 on TPL-TCH. With `icon` the same chip holds an icon instead of a number
 *  and `label` names it for screen readers (tab "Bảng chuẩn hóa": amber chip with a warning sign, CR-034 B2). */
export default function CountBadge({ n, tone = 'plain', title, icon: Icon, label }: Props) {
  return (
    <span title={title} role={Icon ? 'img' : undefined} aria-label={Icon ? label : undefined}
      className={`inline-grid h-5 min-w-6 place-items-center rounded-full px-1.5 text-xs font-semibold tabular-nums ${TONE[tone]}`}>
      {Icon ? <Icon aria-hidden className="size-3.5" /> : n}
    </span>
  )
}
