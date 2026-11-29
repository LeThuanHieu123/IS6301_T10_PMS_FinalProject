// Menu 7.1 (CR-002): the layout the user picked last time (horizontal / vertical), kept in this browser only.
export type Layout = 'horizontal' | 'vertical'

const KEY = 'pms.orgLayout'

export function loadLayout(): Layout {
  try {
    return localStorage.getItem(KEY) === 'vertical' ? 'vertical' : 'horizontal'
  } catch {
    return 'horizontal'
  }
}

export function saveLayout(l: Layout) {
  try {
    localStorage.setItem(KEY, l)
  } catch {
    /* storage blocked: the choice simply is not remembered */
  }
}
