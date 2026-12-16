// GSAP timeline choreography for the KPI progress bar (CR-035 round 3, docs/design/06_UI_Standard.md section 9).
// Uses transform (xPercent, y, scale) and opacity (autoAlpha) only — no layout work per frame (CR-028 mục 6).
// Disabled completely when the OS prefers reduced motion: final state at once, no ripple.
import { useRef, type RefObject } from 'react'
import gsap from 'gsap'
import { useGSAP } from '@gsap/react'
import { prefersReducedMotion } from '@/lib/motion'
import { formatCount, type CountSpec } from '@/lib/progress'

gsap.registerPlugin(useGSAP)

export type ProgressMotionArgs = {
  scope: RefObject<HTMLElement | null>
  baseRef: RefObject<HTMLElement | null>
  overRef: RefObject<HTMLElement | null>
  knobRef: RefObject<HTMLElement | null>
  rippleRef: RefObject<HTMLElement | null>
  figureRef?: RefObject<HTMLElement | null>
  badgeRef?: RefObject<HTMLElement | null>
  value: number
  figure: string
  count: CountSpec | null
  thin?: boolean
  onVisualReached: (reached: boolean) => void
}

type Prev = { mounted: boolean; value: number; reached: boolean; over: boolean; num: number }

const baseXOf = (v: number) => -(1 - Math.min(v, 100) / 100) * 100
const overRatioOf = (v: number) => (v > 100 ? Math.min(v - 100, 50) / 50 : 0)
const overXOf = (v: number) => -(1 - overRatioOf(v)) * 100

/** Runs the entrance sequence on first mount (Indigo fill → knob pop + single ripple at 100% → Emerald overshoot fill →
 *  badge fade-in, while figure counts up) and smoothly transitions on later value updates (pop + ripple only when crossing
 *  from below 100 to 100 or more). */
export function useProgressMotion(args: ProgressMotionArgs) {
  const { scope, baseRef, overRef, knobRef, rippleRef, figureRef, badgeRef, value, figure, count, thin, onVisualReached } = args
  const prevRef = useRef<Prev>({ mounted: false, value: 0, reached: false, over: false, num: 0 })
  const tlRef = useRef<gsap.core.Timeline | null>(null)
  const liveNumRef = useRef(0)

  useGSAP(() => {
    tlRef.current?.kill()
    tlRef.current = null

    const reached = value >= 100
    const over = value > 100
    const baseX = baseXOf(value)
    const overRatio = overRatioOf(value)
    const overX = overXOf(value)
    const targetNum = count ? count.value : 0
    const reduced = prefersReducedMotion()
    const prev = prevRef.current

    const snapFinal = () => {
      if (baseRef.current) gsap.set(baseRef.current, { xPercent: baseX })
      if (overRef.current) gsap.set(overRef.current, { xPercent: overX })
      if (knobRef.current) gsap.set(knobRef.current, { scale: 1 })
      if (rippleRef.current) gsap.set(rippleRef.current, { scale: 1, autoAlpha: 0 })
      if (badgeRef?.current) gsap.set(badgeRef.current, { autoAlpha: 1, y: 0, clearProps: 'transform,opacity,visibility' })
      if (figureRef?.current) figureRef.current.textContent = figure
      liveNumRef.current = targetNum
      onVisualReached(reached)
    }

    if (reduced) {
      snapFinal()
      prevRef.current = { mounted: true, value, reached, over, num: targetNum }
      return
    }

    const tl = gsap.timeline()
    tlRef.current = tl

    const addPopAndRipple = (at: number) => {
      tl.call(() => onVisualReached(true), [], at)
      if (thin) return
      if (knobRef.current) {
        tl.fromTo(knobRef.current, { scale: 0.4 }, { scale: 1, duration: 0.35, ease: 'back.out(2.3)', clearProps: 'transform' }, at)
      }
      if (rippleRef.current) {
        tl.fromTo(rippleRef.current, { scale: 1, autoAlpha: 0.65 }, { scale: 2.3, autoAlpha: 0, duration: 0.7, ease: 'power2.out' }, at)
      }
    }

    const addCount = (from: number, dur: number) => {
      if (!figureRef?.current) return
      if (!count || dur <= 0) {
        figureRef.current.textContent = figure
        liveNumRef.current = targetNum
        return
      }
      const proxy = { n: from }
      figureRef.current.textContent = formatCount(from, count.decimals, count.suffix)
      tl.to(proxy, {
        n: targetNum,
        duration: dur,
        ease: 'power2.out',
        onUpdate: () => {
          liveNumRef.current = proxy.n
          if (figureRef.current) figureRef.current.textContent = formatCount(proxy.n, count.decimals, count.suffix)
        },
        onComplete: () => {
          liveNumRef.current = targetNum
          if (figureRef.current) figureRef.current.textContent = figure
        },
      }, 0)
    }

    const addBadgeIn = (at: number) => {
      if (thin || !over || !badgeRef?.current) return
      tl.fromTo(
        badgeRef.current,
        { autoAlpha: 0, y: 6 },
        { autoAlpha: 1, y: 0, duration: 0.25, ease: 'power2.out', clearProps: 'transform,opacity,visibility' },
        at,
      )
    }

    if (!prev.mounted) {
      // First appearance (e.g. drawer opened or switched to a new KPI)
      if (value <= 0) {
        snapFinal()
      } else {
        const baseRatio = Math.min(value, 100) / 100
        const baseDur = Math.max(0.25, 0.7 * baseRatio)
        if (baseRef.current) gsap.set(baseRef.current, { xPercent: -100 })
        if (overRef.current) gsap.set(overRef.current, { xPercent: -100 })
        if (rippleRef.current) gsap.set(rippleRef.current, { scale: 1, autoAlpha: 0 })
        if (!thin && badgeRef?.current) gsap.set(badgeRef.current, { autoAlpha: 0, y: 6 })
        onVisualReached(false)

        if (baseRef.current) tl.to(baseRef.current, { xPercent: baseX, duration: baseDur, ease: 'power2.out' }, 0)
        if (reached) addPopAndRipple(baseDur)

        let totalDur = baseDur
        if (over && overRef.current) {
          const overStart = baseDur + 0.08
          const overDur = Math.max(0.3, 0.45 * Math.max(overRatio, 0.45))
          tl.to(overRef.current, { xPercent: overX, duration: overDur, ease: 'back.out(1.4)' }, overStart)
          totalDur = overStart + overDur
          addBadgeIn(Math.max(0, totalDur - 0.1))
        }
        addCount(0, totalDur)
      }
      prevRef.current = { mounted: true, value, reached, over, num: targetNum }
      return
    }

    // Subsequent update (user edited achievement)
    const crossedUp = !prev.reached && reached
    const crossedDown = prev.reached && !reached
    const becameOver = !prev.over && over
    const startNum = liveNumRef.current

    if (value <= 0) {
      onVisualReached(false)
      if (baseRef.current) tl.to(baseRef.current, { xPercent: -100, duration: 0.25, ease: 'power2.out' }, 0)
      if (figureRef?.current) figureRef.current.textContent = figure
      liveNumRef.current = 0
    } else if (crossedUp) {
      const gap = Math.max(0, 100 - Math.min(prev.value, 100)) / 100
      const baseDur = Math.max(0.2, 0.55 * gap)
      if (overRef.current) gsap.set(overRef.current, { xPercent: -100 })
      if (!thin && badgeRef?.current) gsap.set(badgeRef.current, { autoAlpha: 0, y: 6 })
      if (baseRef.current) tl.to(baseRef.current, { xPercent: 0, duration: baseDur, ease: 'power2.out' }, 0)
      addPopAndRipple(baseDur)

      let totalDur = baseDur
      if (over && overRef.current) {
        const overStart = baseDur + 0.08
        const overDur = Math.max(0.3, 0.45 * Math.max(overRatio, 0.45))
        tl.to(overRef.current, { xPercent: overX, duration: overDur, ease: 'back.out(1.4)' }, overStart)
        totalDur = overStart + overDur
        addBadgeIn(Math.max(0, totalDur - 0.1))
      }
      addCount(startNum, totalDur)
    } else if (reached) {
      // Already >= 100 and staying >= 100: no pop, no ripple
      onVisualReached(true)
      if (baseRef.current) gsap.set(baseRef.current, { xPercent: 0 })
      let totalDur = 0.35
      if (over && overRef.current) {
        if (becameOver) {
          gsap.set(overRef.current, { xPercent: -100 })
          if (!thin && badgeRef?.current) gsap.set(badgeRef.current, { autoAlpha: 0, y: 6 })
          totalDur = Math.max(0.3, 0.45 * Math.max(overRatio, 0.45))
          tl.to(overRef.current, { xPercent: overX, duration: totalDur, ease: 'back.out(1.4)' }, 0)
          addBadgeIn(Math.max(0, totalDur - 0.1))
        } else {
          tl.to(overRef.current, { xPercent: overX, duration: totalDur, ease: 'power2.out' }, 0)
          if (!thin && badgeRef?.current) {
            tl.to(badgeRef.current, { autoAlpha: 1, y: 0, duration: 0.2, ease: 'power2.out', clearProps: 'transform,opacity,visibility' }, 0)
          }
        }
      }
      addCount(startNum, totalDur)
    } else {
      // < 100 (either stayed < 100 or crossed down from >= 100): no pop, no ripple
      if (crossedDown) onVisualReached(false)
      if (baseRef.current) tl.to(baseRef.current, { xPercent: baseX, duration: 0.35, ease: 'power2.out' }, 0)
      addCount(startNum, 0.35)
    }

    prevRef.current = { mounted: true, value, reached, over, num: targetNum }
  }, { scope, dependencies: [value, figure, count?.value, count?.decimals, count?.suffix, thin] })
}
