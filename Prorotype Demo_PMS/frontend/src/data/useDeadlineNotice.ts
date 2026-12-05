// The notice bar "Hạn đánh giá Mid-Year" closed by its X is remembered in this browser, per person, goal sheet and cycle
// (decision 0028 C3, CR-026 mục G). localStorage may be missing or refuse (private window, blocked data): then the bar simply
// comes back each time it is opened, nothing breaks.
import { useEffect, useState } from 'react'
import { useAuth } from '@/data/auth'
import type { MidYear } from '@/data/midyear'
import { phaseOf } from '@/data/yearend'

const read = (key: string) => {
  try { return localStorage.getItem(key) === '1' } catch { return false }
}

export function useDeadlineNotice(b: MidYear) {
  const who = useAuth().me?.emp_code ?? ''
  const key = `pms.${phaseOf(b) === 'YE' ? 'ye' : 'my'}-deadline-closed.${who}.${b.goal_sheet_id}.${b.cycle_code}`
  const [closed, setClosed] = useState(() => read(key))
  useEffect(() => { setClosed(read(key)) }, [key])             // another person, goal sheet or cycle: read its own memory
  const set = (v: boolean) => {
    setClosed(v)
    try { if (v) localStorage.setItem(key, '1'); else localStorage.removeItem(key) } catch { /* the page still works without it */ }
  }
  return { closed, close: () => set(true), reopen: () => set(false) }
}
