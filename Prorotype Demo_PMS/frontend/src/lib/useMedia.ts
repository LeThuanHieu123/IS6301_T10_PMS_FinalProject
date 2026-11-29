import { useSyncExternalStore } from 'react'

/** True while the CSS media query matches, e.g. useMedia('(min-width: 768px)'); updates when the window is resized. */
export function useMedia(query: string): boolean {
  return useSyncExternalStore(
    (onChange) => {
      const m = window.matchMedia(query)
      m.addEventListener('change', onChange)
      return () => m.removeEventListener('change', onChange)
    },
    () => window.matchMedia(query).matches,
    () => false,
  )
}
