import { type RefObject, useLayoutEffect, useRef, useState } from 'react'

/** Sideways scrollbar of a wide table that stays at the bottom of the screen while the table goes on below it (decision
 *  0024 B5, menu 3 "không scroll ngang được": the frame's own bar was under the fold, so a plain mouse had nothing to
 *  drag). It mirrors the table frame: dragging it scrolls the table and the other way round; the frame's own bar is hidden
 *  (`data-own-bar`, index.css). Shown only while the table is wider than its frame. */
export default function StickyScrollbar({ table }: { table: RefObject<HTMLTableElement | null> }) {
  const bar = useRef<HTMLDivElement>(null)
  const [size, setSize] = useState({ inner: 0, wide: false })
  useLayoutEffect(() => {
    const box = table.current?.parentElement
    const b = bar.current
    if (!box || !b) return
    box.setAttribute('data-own-bar', '')
    const measure = () => setSize({ inner: box.scrollWidth, wide: box.scrollWidth > box.clientWidth + 1 })
    const fromBox = () => { if (b.scrollLeft !== box.scrollLeft) b.scrollLeft = box.scrollLeft }
    const fromBar = () => { if (box.scrollLeft !== b.scrollLeft) box.scrollLeft = b.scrollLeft }
    measure()
    const watch = new ResizeObserver(measure)
    watch.observe(box)
    if (table.current) watch.observe(table.current)
    box.addEventListener('scroll', fromBox, { passive: true })
    b.addEventListener('scroll', fromBar, { passive: true })
    return () => {
      watch.disconnect()
      box.removeEventListener('scroll', fromBox)
      b.removeEventListener('scroll', fromBar)
    }
  }, [table])
  return (
    <div ref={bar} aria-hidden data-sticky-bar className={`sticky bottom-0 z-20 overflow-x-auto overflow-y-hidden border-t bg-card ${size.wide ? '' : 'hidden'}`}>
      <div style={{ width: size.inner, height: 1 }} />
    </div>
  )
}
