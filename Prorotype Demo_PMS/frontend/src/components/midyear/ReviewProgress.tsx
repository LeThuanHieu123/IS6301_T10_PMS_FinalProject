import { num } from '@/lib/progress'

type Props = { fill: number | null | undefined; progress: number | null | undefined; label: string; thin?: boolean }

/** A progress bar with its number on the right (decision 0027 B6): the bar never goes past full, the number is the real one
 *  (107% stays 107%). `progress` null with a fill = beaten the target (a KPI where lower is better, achievement 0). Both
 *  come from the backend (BR-17), nothing is computed here. */
export default function ReviewProgress({ fill, progress, label, thin }: Props) {
  const width = fill === null || fill === undefined ? 0 : Math.min(fill, 100)
  const text = progress === null || progress === undefined ? (fill === null || fill === undefined ? '—' : 'Vượt mức') : `${num(progress)}%`
  return (
    <div className="flex items-center gap-3">
      <div role="progressbar" aria-label={label} aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(width)} aria-valuetext={text}
        className={`flex-1 overflow-hidden rounded-full bg-muted ${thin ? 'h-1.5' : 'h-3'}`}>
        <div className="h-full rounded-full bg-tertiary transition-[width] duration-300" style={{ width: `${width}%` }} />
      </div>
      <span className={`shrink-0 text-right font-semibold tabular-nums ${thin ? 'w-12 text-xs' : 'w-16 text-sm'}`}>{text}</span>
    </div>
  )
}
