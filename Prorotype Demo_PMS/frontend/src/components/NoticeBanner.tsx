import type { ReactNode } from 'react'
import { CircleAlert, Info, TriangleAlert, X } from 'lucide-react'
import { FOCUS_RING } from '@/lib/focus'
import { NOTICE_CLASS, type NoticeTone } from '@/lib/status'

const ICON = { info: Info, warning: TriangleAlert, danger: CircleAlert }

type Props = {
  tone: NoticeTone                                  // info = information / reminder, warning = caution, danger = error / blocked
  title: string
  children?: ReactNode                              // the lines under the title, one thing per line
  onClose?: () => void                              // shows the X; the page decides how the closing is remembered
  className?: string
}

/** The shared notice bar (decision 0028 B7, CR-026 mục G): an icon, a bold title, the lines under it and, when `onClose` is
 *  given, an X ("Đóng"). The colour has the same meaning as the status colours (lib/status.ts, NOTICE_CLASS); colour is never
 *  the only sign: the icon and the title are always there. A `danger` bar is announced as an alert, the others politely. */
export default function NoticeBanner({ tone, title, children, onClose, className = '' }: Props) {
  const c = NOTICE_CLASS[tone]
  const Icon = ICON[tone]
  return (
    <div role={tone === 'danger' ? 'alert' : 'status'} className={`flex items-start gap-3 rounded-xl border px-5 py-4 ${c.box} ${className}`}>
      <Icon aria-hidden className={`mt-0.5 size-5 shrink-0 ${c.icon}`} />
      <div className="min-w-0 flex-1 space-y-1">
        <p className="text-sm font-semibold">{title}</p>
        {children && <div className="space-y-0.5 text-sm">{children}</div>}
      </div>
      {onClose && (
        <button type="button" aria-label="Đóng" onClick={onClose} className={`-m-1 shrink-0 rounded-md p-1 hover:bg-black/5 dark:hover:bg-white/10 ${FOCUS_RING}`}>
          <X aria-hidden className="size-4" />
        </button>
      )}
    </div>
  )
}
