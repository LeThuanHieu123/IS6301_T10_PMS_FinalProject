import { useId, useState, type RefObject } from 'react'
import { Check } from 'lucide-react'
import { FOCUS_RING } from '@/lib/focus'

type Props = {
  /** True target state (fill >= 100), written to `data-reached` immediately for semantics and tests. */
  reached: boolean
  /** Visual state: flips to Emerald with check the moment the Indigo fill reaches the 75% mark. */
  visualReached: boolean
  /** Text shown in the hover/focus flag and `aria-label` (e.g. "Mục tiêu · 4,2 điểm / 5", "Mốc giữa năm · 60 tiết"). */
  targetLabel?: string
  thin?: boolean
  knobRef: RefObject<HTMLSpanElement | null>
  rippleRef: RefObject<HTMLSpanElement | null>
}

/** Target marker on the fixed 75% line of the KPI progress bar (CR-035 round 3, design A1 + A2):
 *  - Normal: 22 px circle above the bar (white + 2.5 px ink border while below 100%, filled Emerald with white check once
 *    reached), focusable (`tabIndex=0`, Rose focus ring) with a small dark flag shown above it only on hover / focus.
 *  - `thin`: a 3 px vertical tick taller than the bar (ink, Emerald when reached), no flag, no ripple. */
export default function TargetKnob({ reached, visualReached, targetLabel, thin, knobRef, rippleRef }: Props) {
  const [hovered, setHovered] = useState(false)
  const [focused, setFocused] = useState(false)
  const tipId = useId()
  const label = targetLabel ?? 'Mục tiêu · 100%'
  const open = hovered || focused

  if (thin) {
    return (
      <span
        aria-hidden
        data-testid="progress-target-tick"
        data-reached={reached ? 'true' : 'false'}
        className={`pointer-events-none absolute top-1/2 left-3/4 z-20 h-3 w-[3px] -translate-x-1/2 -translate-y-1/2 rounded-full transition-colors duration-150 motion-reduce:transition-none ${
          visualReached ? 'bg-chart-2' : 'bg-ink'
        }`}
      />
    )
  }

  return (
    <div className="absolute top-1/2 left-3/4 z-20 -translate-x-1/2 -translate-y-1/2">
      <span
        ref={rippleRef}
        aria-hidden
        className="pointer-events-none invisible absolute inset-0 rounded-full border-2 border-chart-2 opacity-0 will-change-transform"
      />
      <span
        ref={knobRef}
        tabIndex={0}
        role="img"
        aria-label={label}
        aria-describedby={open ? tipId : undefined}
        data-testid="progress-target-tick"
        data-reached={reached ? 'true' : 'false'}
        onMouseEnter={() => setHovered(true)}
        onMouseLeave={() => setHovered(false)}
        onFocus={() => setFocused(true)}
        onBlur={() => setFocused(false)}
        onKeyDown={(e) => {
          if (e.key === 'Escape') {
            setHovered(false)
            setFocused(false)
          }
        }}
        className={`relative flex size-[22px] items-center justify-center rounded-full border-[2.5px] transition-colors duration-150 will-change-transform motion-reduce:transition-none ${
          visualReached ? 'border-chart-2 bg-chart-2 text-white' : 'border-ink bg-card text-ink'
        } ${FOCUS_RING}`}
      >
        {visualReached && <Check aria-hidden className="size-3" strokeWidth={3} />}
      </span>
      {open && (
        <div
          id={tipId}
          role="tooltip"
          className={`pointer-events-none absolute bottom-full left-1/2 z-30 mb-2 -translate-x-1/2 rounded-md px-2.5 py-1 text-[11px] leading-4 font-medium whitespace-nowrap text-white shadow-sm animate-in fade-in-0 zoom-in-95 duration-150 motion-reduce:animate-none ${
            visualReached ? 'bg-chart-2' : 'bg-ink'
          }`}
        >
          {label}
          <span
            aria-hidden
            className={`absolute top-full left-1/2 -mt-1 size-2 -translate-x-1/2 rotate-45 ${
              visualReached ? 'bg-chart-2' : 'bg-ink'
            }`}
          />
        </div>
      )}
    </div>
  )
}
