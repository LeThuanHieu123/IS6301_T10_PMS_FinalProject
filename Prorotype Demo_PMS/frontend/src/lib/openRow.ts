// Double-click opens the detail of a row or a card, the same place "Xem chi tiết" goes to (decision 0027 B4, CR-025
// mục B.1; standard section 6). A click on something interactive inside the row is that thing's own click.
import type { MouseEvent } from 'react'

const INTERACTIVE = 'a, button, input, textarea, select, [role=menuitem], [role=switch]'

/** `onDoubleClick` handler of a row / card, or undefined when the row has no detail. Clears the text the two clicks
 *  just selected. */
export function openOnDouble(open?: () => void) {
  if (!open) return undefined
  return (e: MouseEvent) => {
    if ((e.target as HTMLElement).closest(INTERACTIVE)) return
    window.getSelection()?.removeAllRanges()
    open()
  }
}
