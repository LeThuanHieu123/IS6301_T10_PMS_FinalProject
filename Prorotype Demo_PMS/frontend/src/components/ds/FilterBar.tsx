import { type ReactNode, useRef } from 'react'
import { SlidersHorizontal, X } from 'lucide-react'
import { FOCUS_RING } from '@/lib/focus'
import { useEnter } from '@/lib/motion'
import Pick, { type Opt } from '@/components/Pick'
import { Button } from '@/components/ui/button'
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/popover'

/** One filter field. `resetTo` is the value that means "not filtered" ('' unless said otherwise, e.g. status 'Active'). */
export type FilterField = {
  key: string
  label: string
  value: string
  options: Opt[]
  onChange: (v: string) => void
  resetTo?: string
  disabled?: boolean
  hint?: string
}

type Props = {
  search?: ReactNode        // a SearchBox (or the org chart person search)
  fields?: FilterField[]    // every filter field of the screen; all of them live in the "Bộ lọc" popover
  onReset?: () => void      // resets all fields at once; without it each field's onChange is called with its resetTo
  children?: ReactNode      // view switches that are not filters (e.g. layout of the org chart)
  aside?: ReactNode         // right side: the screen's main action
}

/** The one filter pattern of PMS (CR-008 round 5, decision 0009 P2, standard section 7): a search box, a "Bộ lọc"
 *  button holding every filter field, and one chip per active filter (× removes it) with "Xóa bộ lọc". */
export default function FilterBar({ search, fields = [], onReset, children, aside }: Props) {
  const active = fields.filter((f) => f.value !== (f.resetTo ?? ''))
  const chips = useRef<HTMLDivElement>(null)
  useEnter(chips, [active.length])
  const resetAll = onReset ?? (() => active.forEach((f) => f.onChange(f.resetTo ?? '')))
  return (
    <div className="space-y-2.5">
      <div className="flex flex-wrap items-center gap-2">
        {search}
        {fields.length > 0 && (
          <Popover>
            <PopoverTrigger asChild>
              <Button variant="outline">
                <SlidersHorizontal className="size-4" />Bộ lọc
                {active.length > 0 && (
                  <span aria-label={`${active.length} bộ lọc đang bật`} className="grid h-5 min-w-5 place-items-center rounded-full bg-primary px-1.5 text-xs font-semibold text-primary-foreground">{active.length}</span>
                )}
              </Button>
            </PopoverTrigger>
            <PopoverContent align="start" className="w-[26rem] max-w-[calc(100vw-2rem)] space-y-4">
              <div className="text-sm font-semibold">Bộ lọc</div>
              <div className="grid grid-cols-2 gap-x-3 gap-y-3">
                {fields.map((f) => (
                  <div key={f.key} className="space-y-1">
                    <Pick label={f.label} value={f.value} onChange={f.onChange} options={f.options} disabled={f.disabled} />
                    {f.hint && <p className="text-xs text-muted-foreground">{f.hint}</p>}
                  </div>
                ))}
              </div>
              <div className="flex items-center justify-between border-t pt-3">
                <span className="text-xs text-muted-foreground">Chọn là lọc ngay.</span>
                <Button variant="ghost" size="sm" disabled={!active.length} onClick={resetAll}>Đặt lại</Button>
              </div>
            </PopoverContent>
          </Popover>
        )}
        {children}
        {aside && <div className="ml-auto flex flex-wrap items-center gap-2">{aside}</div>}
      </div>
      {active.length > 0 && (
        <div ref={chips} className="flex flex-wrap items-center gap-2">
          {active.map((f) => (
            <button key={f.key} type="button" onClick={() => f.onChange(f.resetTo ?? '')} title={`Bỏ lọc ${f.label}`}
              className={`inline-flex min-h-7 items-center gap-1 rounded-full bg-primary/10 py-1 pr-2 pl-3 text-xs font-medium text-primary transition-colors hover:bg-primary/15 ${FOCUS_RING}`}>
              {f.label}: {f.options.find((o) => o.value === f.value)?.label ?? f.value}
              <X aria-hidden className="size-3.5" />
            </button>
          ))}
          <button type="button" onClick={resetAll} className={`inline-flex min-h-7 items-center rounded-md px-1 text-xs font-medium text-primary hover:underline ${FOCUS_RING}`}>Xóa bộ lọc</button>
        </div>
      )}
    </div>
  )
}
