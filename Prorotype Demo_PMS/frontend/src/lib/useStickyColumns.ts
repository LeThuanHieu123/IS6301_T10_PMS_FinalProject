import { type RefObject, useLayoutEffect } from 'react'

/** Keeps the first `count` columns of a table in view when its frame scrolls sideways (CR-016 mục 4, decision 0016 B4).
 *  Writes on the frame (the table's parent): `--lock-<i>` = left edge of locked column i, `--view-w` = the frame width
 *  (a row opened under a row stays that wide), `data-overflow` while the table is wider than the frame, and
 *  `data-scrolled-left` / `data-scrolled-right` while part of the table is hidden on that side (the edge of the locked
 *  columns then shows a line, `index.css`). Measured again when the rows or the page change. */
export function useStickyColumns(table: RefObject<HTMLTableElement | null>, count: number, rows: unknown, page: string) {
  useLayoutEffect(() => {
    const t = table.current
    const box = t?.parentElement
    if (!t || !box) return
    const edges = () => {
      box.toggleAttribute('data-scrolled-left', box.scrollLeft > 0)
      box.toggleAttribute('data-scrolled-right', box.scrollLeft + box.clientWidth < box.scrollWidth - 1)
    }
    let decidedAt = -1                                     // frame width the overflow choice was made for
    const measure = () => {
      if (box.clientWidth !== decidedAt) {
        // does the table fit with the narrow name (9rem)? If not it scrolls anyway, so the name gets 14rem and keeps to
        // 2 lines (index.css). Decided once per frame width, so the wider name cannot flip the choice back and forth.
        decidedAt = box.clientWidth
        box.removeAttribute('data-overflow')
        box.toggleAttribute('data-overflow', box.scrollWidth > box.clientWidth + 1)   // reading scrollWidth lays out first
      }
      const heads = t.tHead?.rows[0]?.cells
      let left = 0
      for (let i = 0; heads && i < Math.min(count, heads.length); i++) {
        box.style.setProperty(`--lock-${i}`, `${left}px`)
        left += heads[i].offsetWidth                       // offsetWidth, not offsetLeft: a sticky cell moves while scrolling
      }
      box.style.setProperty('--view-w', `${box.clientWidth}px`)
      edges()
    }
    measure()
    const watch = new ResizeObserver(measure)
    watch.observe(box)
    watch.observe(t)
    box.addEventListener('scroll', edges, { passive: true })
    return () => {
      watch.disconnect()
      box.removeEventListener('scroll', edges)
    }
  }, [table, count, rows, page])
}
