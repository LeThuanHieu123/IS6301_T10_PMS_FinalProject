import { type ReactNode, useLayoutEffect, useRef, useState } from 'react'
import { FOCUS_RING } from '@/lib/focus'

type Props = {
  children: ReactNode
  /** Changes when the text is another text (another KPI): the block closes again and is measured again. */
  resetKey?: string
  className?: string
}

/** A text cut after 3 lines with "Xem thêm" / "Thu gọn" (CR-026 mục F). The button shows only when the text is really cut:
 *  the first lines are measured (`scrollHeight > clientHeight`) again when the text changes (`resetKey`) and when the box
 *  changes size (a wider drawer, a smaller window). Shared by the description of a KPI and of a KRA. */
export default function ClampText({ children, resetKey, className = '' }: Props) {
  const box = useRef<HTMLDivElement>(null)
  const [open, setOpen] = useState(false)
  const [cut, setCut] = useState(false)
  useLayoutEffect(() => { setOpen(false) }, [resetKey])
  useLayoutEffect(() => {
    const el = box.current
    if (!el || open) return                                  // open: the whole text shows, nothing to measure
    const measure = () => setCut(el.scrollHeight > el.clientHeight + 1)
    measure()
    const watch = new ResizeObserver(measure)
    watch.observe(el)
    return () => watch.disconnect()
  }, [open, resetKey])
  return (
    <div className={className}>
      <div ref={box} className={open ? '' : 'line-clamp-3'}>{children}</div>
      {(cut || open) && (
        <button type="button" aria-expanded={open} onClick={() => setOpen(!open)} className={`mt-1.5 rounded-sm text-sm font-medium text-primary hover:underline ${FOCUS_RING}`}>
          {open ? 'Thu gọn' : 'Xem thêm'}
        </button>
      )}
    </div>
  )
}
