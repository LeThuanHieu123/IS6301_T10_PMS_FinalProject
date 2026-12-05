import { num } from '@/lib/progress'

type Props = {
  fill: number | null | undefined; progress: number | null | undefined; label: string
  thin?: boolean
  /** The text read out for the bar when the figure is shown elsewhere (the progress block shows "4,2 điểm / 5" itself). */
  valueText?: string
  /** The figure is drawn by the block around the bar: here only the bar. */
  bare?: boolean
}

/** A progress bar with its number on the right (decision 0027 B6): the bar never goes past full, the number is the real one
 *  (107% stays 107%). `progress` null with a fill = beaten the target (a KPI where lower is better, achievement 0). Both
 *  come from the backend (BR-17), nothing is computed here. The fill slides with `transform` (CR-028 mục 6: no layout work
 *  per frame), and does not move when the OS asks for reduced motion. */
export default function ReviewProgress({ fill, progress, label, thin, valueText, bare }: Props) {
  const width = fill === null || fill === undefined ? 0 : Math.min(Math.max(fill, 0), 100)
  const text = progress === null || progress === undefined ? (fill === null || fill === undefined ? '—' : 'Vượt mức') : `${num(progress)}%`
  const bar = (
    <div role="progressbar" aria-label={label} aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(width)} aria-valuetext={valueText ?? text}
      className={`relative flex-1 overflow-hidden rounded-full bg-tertiary/10 ${thin ? 'h-1.5' : 'h-3'}`}>
      <div className="absolute inset-0 rounded-full bg-tertiary transition-transform duration-300 ease-out motion-reduce:transition-none"
        style={{ transform: `translateX(-${100 - width}%)` }} />
    </div>
  )
  if (bare) return bar
  return (
    <div className="flex items-center gap-3">
      {bar}
      <span className={`shrink-0 text-right font-semibold tabular-nums ${thin ? 'w-12 text-xs' : 'w-16 text-sm'}`}>{text}</span>
    </div>
  )
}
