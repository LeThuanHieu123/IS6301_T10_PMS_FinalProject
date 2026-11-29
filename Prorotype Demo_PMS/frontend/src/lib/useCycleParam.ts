// The chosen cycle of 2.2 and menu 3 (bộ lọc chủ đạo, decision 0022 B3) and the chosen campus of menu 3 for Corporate HR
// (decision 0024 B1) live on the URL (?cycle=CYC-2026&campus=C01), so ← from a detail page comes back to the same list and
// a link can be shared. '' = the backend's default (the cycle the reader's campus works on, else the newest; every campus).
import { useSearchParams } from 'react-router'

function useUrlParam(name: string): [string, (value: string) => void] {
  const [params, setParams] = useSearchParams()
  const value = params.get(name) ?? ''
  const setValue = (v: string) => setParams((p) => {
    const next = new URLSearchParams(p)
    if (v) next.set(name, v)
    else next.delete(name)
    return next
  }, { replace: true })
  return [value, setValue]
}

export const useCycleParam = () => useUrlParam('cycle')
export const useCampusParam = () => useUrlParam('campus')

/** Link to a page with the chosen cycle kept on it. */
export const withCycle = (to: string, cycle: string | null | undefined) => (cycle ? `${to}?cycle=${encodeURIComponent(cycle)}` : to)
