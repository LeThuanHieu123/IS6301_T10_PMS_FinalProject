import { useRef, useState, type Ref, type RefObject } from 'react'
import { TrendingUp } from 'lucide-react'
import { prefersReducedMotion, useProgressMotion } from '@/lib/motion'
import { decimalCount, num, type CountSpec } from '@/lib/progress'
import TargetKnob from '@/components/midyear/TargetKnob'

type Props = {
  fill: number | null | undefined; progress: number | null | undefined; label: string
  thin?: boolean
  /** The text read out for the bar when the figure is shown elsewhere (the progress block shows "4,2 điểm / 5" itself). */
  valueText?: string
  /** Target flag text on knob hover/focus and knob `aria-label` (e.g. "Mục tiêu · 4,2 điểm / 5"). */
  targetLabel?: string
  /** Numeric count-up specification when the figure is drawn outside (`bare`). */
  count?: CountSpec | null
  /** External figure and badge refs so `KpiProgress` synchronizes count-up and badge entrance with the bar timeline. */
  figureRef?: RefObject<HTMLElement | null>
  badgeRef?: RefObject<HTMLElement | null>
  /** The figure is drawn by the block around the bar: here only the bar. */
  bare?: boolean
}

const MAX_FILL = 200

/** Small Emerald badge shown next to the progress figure whenever fill > 100% (CR-035). */
export function OverTargetBadge({ ref }: { ref?: Ref<HTMLSpanElement> }) {
  return (
    <span
      ref={ref}
      className="inline-flex shrink-0 items-center gap-1.5 rounded-full bg-brand/10 px-2.5 py-0.5 text-xs font-medium whitespace-nowrap text-brand will-change-transform"
    >
      <TrendingUp aria-hidden className="size-3.5" />
      Vượt mục tiêu
    </span>
  )
}

/** Fixed-layout KPI progress bar (CR-035 round 3, design A1 + A2):
 *  - 0..75% of the track represents 0..100% progress (Indigo tint track, Indigo fill).
 *  - 75..100% is the over-target zone for 100..150%+ (dashed Emerald border + light tint, Emerald `--chart-2` fill; values
 *    above 150% and the Lower/achievement-0 case with fill 200 fill the zone completely while keeping the real figure).
 *  - At the 75% line sits `TargetKnob` (22 px circle with check when >= 100% and hover/focus flag; 3 px tick when `thin`).
 *  - Animated via GSAP timeline in `lib/progressMotion.ts` (transform/opacity only; instant when prefers-reduced-motion).
 *  - Numbers come from the backend (BR-17); nothing is computed here. */
export default function ReviewProgress({
  fill, progress, label, thin, valueText, targetLabel, count, figureRef, badgeRef, bare,
}: Props) {
  const value = fill === null || fill === undefined ? 0 : Math.min(Math.max(fill, 0), MAX_FILL)
  const reached = value >= 100
  const over = value > 100
  const text = progress === null || progress === undefined ? (fill === null || fill === undefined ? '—' : 'Vượt mức') : `${num(progress)}%`
  const figure = valueText ?? text
  const countSpec: CountSpec | null = count !== undefined
    ? count
    : progress === null || progress === undefined
      ? null
      : { value: Number(progress.toFixed(2)), decimals: decimalCount(progress), suffix: '%' }

  const [visualReached, setVisualReached] = useState(() => (prefersReducedMotion() || thin ? reached : false))
  const scopeRef = useRef<HTMLDivElement>(null)
  const baseRef = useRef<HTMLDivElement>(null)
  const overRef = useRef<HTMLDivElement>(null)
  const knobRef = useRef<HTMLSpanElement>(null)
  const rippleRef = useRef<HTMLSpanElement>(null)
  const ownFigureRef = useRef<HTMLSpanElement>(null)
  const ownBadgeRef = useRef<HTMLSpanElement>(null)

  useProgressMotion({
    scope: scopeRef,
    baseRef,
    overRef,
    knobRef,
    rippleRef,
    figureRef: figureRef ?? (bare ? undefined : ownFigureRef),
    badgeRef: badgeRef ?? (bare ? undefined : ownBadgeRef),
    value,
    figure,
    count: countSpec,
    thin,
    onVisualReached: setVisualReached,
  })

  const bar = (
    <div ref={scopeRef} className={thin ? 'flex-1' : 'flex-1 pt-1.5'}>
      <div
        role="progressbar"
        aria-label={label}
        aria-valuemin={0}
        aria-valuemax={MAX_FILL}
        aria-valuenow={Math.round(value)}
        aria-valuetext={figure}
        className={`relative flex w-full ${thin ? 'h-1.5' : 'h-3'}`}
      >
        <div className="relative h-full w-3/4 overflow-hidden rounded-l-full bg-tertiary/10">
          <div ref={baseRef} className="h-full w-full bg-tertiary will-change-transform" />
        </div>
        <div className="relative h-full w-1/4 overflow-hidden rounded-r-full bg-chart-2/5">
          <div aria-hidden className="pointer-events-none absolute inset-0 rounded-r-full border-[1.5px] border-l-0 border-dashed border-chart-2/45" />
          {over && (
            <div
              ref={overRef}
              data-testid="progress-overflow"
              className="relative z-[1] h-full w-full rounded-r-full bg-chart-2 will-change-transform"
            />
          )}
        </div>
        <TargetKnob
          reached={reached}
          visualReached={visualReached}
          targetLabel={targetLabel}
          thin={thin}
          knobRef={knobRef}
          rippleRef={rippleRef}
        />
      </div>
      {!thin && (
        <div aria-hidden className="relative mt-2 flex items-center justify-between text-[11px] leading-4 text-muted-foreground tabular-nums">
          <span>0</span>
          <span
            className={`absolute top-0 left-3/4 -translate-x-1/2 whitespace-nowrap transition-colors duration-150 motion-reduce:transition-none ${
              visualReached ? 'font-medium text-chart-2' : 'text-muted-foreground'
            }`}
          >
            100%
          </span>
          <span>150%+</span>
        </div>
      )}
    </div>
  )

  if (bare) return bar
  return (
    <div className="flex items-center gap-3">
      {bar}
      <span ref={ownFigureRef} className={`shrink-0 text-right font-semibold tabular-nums ${thin ? 'w-12 text-xs' : 'w-16 text-sm'}`}>{text}</span>
      {!thin && over && <OverTargetBadge ref={ownBadgeRef} />}
    </div>
  )
}
