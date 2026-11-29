import { TONE_CLASS } from '@/lib/status'

type Tone = 'plain' | 'active' | 'waiting'

const TONE: Record<Tone, string> = {
  plain: 'bg-muted text-muted-foreground in-data-active:bg-primary/15 in-data-active:text-primary',
  active: 'bg-primary/10 text-primary',
  waiting: TONE_CLASS.warning,
}

/** Every count next to a tab name or a section title (decision 0019 B4, standard section 6): a small round badge, never
 *  "(5)" in the text. plain: grey, Rose inside the selected tab; active: the selected status tab; waiting: something waits
 *  (tab Yêu cầu sửa đổi). Example: tab "Campus" + 5 on TPL-TCH. */
export default function CountBadge({ n, tone = 'plain', title }: { n: number; tone?: Tone; title?: string }) {
  return (
    <span title={title} className={`inline-grid h-5 min-w-6 place-items-center rounded-full px-1.5 text-xs font-semibold tabular-nums ${TONE[tone]}`}>
      {n}
    </span>
  )
}
