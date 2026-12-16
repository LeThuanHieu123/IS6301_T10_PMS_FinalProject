// The one place for animation (CR-008 round 5, docs/design/06_UI_Standard.md section 9). GSAP, used the way the
// gsap-react / gsap-performance skills say: useGSAP with a scope, transform + opacity only, nothing when the OS asks
// for reduced motion. Animations answer a click (open a menu group, add a filter chip); nothing moves on scroll.
import type { RefObject } from 'react'
import gsap from 'gsap'
import { useGSAP } from '@gsap/react'

gsap.registerPlugin(useGSAP)

export const MOTION = { duration: 0.18, ease: 'power2.out', stagger: 0.02 } as const

/** True when the user turned on "reduce motion" in the OS: then nothing animates. */
export function prefersReducedMotion(): boolean {
  return typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches
}

/** Fade and slide in the children of `ref` each time one of `deps` changes (e.g. a menu group just opened).
 *  Inline styles are removed at the end, so CSS classes take over again. */
export function useEnter(ref: RefObject<HTMLElement | null>, deps: unknown[], y = -4) {
  useGSAP(() => {
    const el = ref.current
    if (!el || !el.children.length || prefersReducedMotion()) return
    gsap.from(el.children, {
      autoAlpha: 0, y, duration: MOTION.duration, ease: MOTION.ease, stagger: MOTION.stagger,
      clearProps: 'opacity,visibility,transform',
    })
  }, { scope: ref, dependencies: deps })
}

export { useProgressMotion, type ProgressMotionArgs } from '@/lib/progressMotion'
