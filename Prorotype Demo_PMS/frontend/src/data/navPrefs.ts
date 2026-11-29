import { useCallback, useState } from 'react'

const KEY = 'pms.nav.collapsed'

function read(): boolean {
  try {
    return localStorage.getItem(KEY) === '1'
  } catch {
    return false                                   // storage blocked (private window): start expanded
  }
}

/** Left menu collapsed or expanded (CR-008 round 6). A per-browser convenience kept in localStorage;
 *  when storage is blocked the choice lives only until the page reloads. */
export function useNavCollapsed(): [boolean, (v: boolean) => void] {
  const [value, setValue] = useState(read)
  const set = useCallback((next: boolean) => {
    setValue(next)
    try {
      localStorage.setItem(KEY, next ? '1' : '0')
    } catch {
      /* storage blocked: keep the choice in memory only */
    }
  }, [])
  return [value, set]
}
