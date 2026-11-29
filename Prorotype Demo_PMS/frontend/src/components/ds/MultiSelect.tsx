import { ChevronDown, X } from 'lucide-react'
import { FIELD_BOX } from '@/lib/field'
import { Checkbox } from '@/components/ui/checkbox'
import { Popover, PopoverAnchor, PopoverContent, PopoverTrigger } from '@/components/ui/popover'

export type MultiOpt = { value: string; label: string; hint?: string; disabled?: boolean }
type Props = {
  id: string                       // also the FormField id: the label is `${id}-label`
  options: MultiOpt[]
  value: string[]
  onChange: (v: string[]) => void
  placeholder?: string
  disabled?: boolean
  invalid?: boolean
  describedBy?: string
  max?: number                     // chips shown before "+N" (sample UI: 2)
}

/** Pick several values from a short list (standard section 9: "chọn nhiều" is this dropdown, never a row of checkboxes).
 *  The closed field shows the picked values as chips with × (past `max` one "+N" chip), like the sample UI (CR-014);
 *  the rest of the field opens the list. Each option is a checkbox row; an option that cannot change shows why under
 *  its name (e.g. a campus whose cycle fixed the policy) and its chip has no ×. */
export default function MultiSelect({ id, options, value, onChange, placeholder = 'Chọn…', disabled, invalid, describedBy, max = 2 }: Props) {
  const picked = options.filter((o) => value.includes(o.value))
  const flip = (v: string, on: boolean) => onChange(on ? [...value, v] : value.filter((x) => x !== v))
  const rest = picked.slice(max)
  const chip = 'inline-flex h-7 max-w-full items-center gap-1 rounded-md bg-muted px-2 text-sm text-foreground'
  return (
    <Popover>
      <PopoverAnchor asChild>
        <div className={`${FIELD_BOX} flex min-h-10 flex-wrap items-center gap-1.5 py-0.5 pr-1 pl-1.5 ${disabled ? 'bg-muted' : ''}`}
          aria-invalid={invalid || undefined} data-disabled={disabled || undefined}>
          {picked.slice(0, max).map((o) => (
            <span key={o.value} className={chip} title={o.label}>
              <span className="truncate">{o.label}</span>
              {!disabled && !o.disabled && (
                <button type="button" aria-label={`Bỏ ${o.label}`} onClick={() => flip(o.value, false)}
                  className="-mr-1 grid size-5 place-items-center rounded text-muted-foreground hover:bg-background hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none">
                  <X aria-hidden className="size-3.5" />
                </button>
              )}
            </span>
          ))}
          {rest.length > 0 && <span className={`${chip} text-muted-foreground`} title={rest.map((o) => o.label).join(', ')}>+{rest.length}</span>}
          <PopoverTrigger asChild>
            <button id={id} type="button" disabled={disabled} aria-labelledby={`${id}-label ${id}-value`} aria-describedby={describedBy}
              aria-invalid={invalid || undefined}
              className="flex h-8 min-w-16 flex-1 items-center justify-between gap-1.5 rounded-md pr-1.5 pl-1.5 text-left text-value outline-none focus-visible:ring-2 focus-visible:ring-ring disabled:cursor-not-allowed">
              <span id={`${id}-value`} className={picked.length ? 'sr-only' : 'truncate text-muted-foreground'}>
                {picked.length ? picked.map((o) => o.label).join(', ') : placeholder}
              </span>
              <ChevronDown aria-hidden className="ml-auto size-4 shrink-0 opacity-60" />
            </button>
          </PopoverTrigger>
        </div>
      </PopoverAnchor>
      <PopoverContent align="start" className="w-(--radix-popover-trigger-width) min-w-48 gap-0 p-1">
        {options.map((o) => (
          <label key={o.value} className={`flex items-start gap-2 rounded-md px-2 py-1.5 text-sm ${o.disabled ? 'cursor-not-allowed text-muted-foreground' : 'cursor-pointer hover:bg-accent'}`}>
            <Checkbox className="mt-0.5" aria-label={o.label} checked={value.includes(o.value)} disabled={o.disabled}
              onCheckedChange={(on) => flip(o.value, !!on)} />
            <span>{o.label}{o.hint && <span className="block text-xs text-muted-foreground">{o.hint}</span>}</span>
          </label>
        ))}
      </PopoverContent>
    </Popover>
  )
}
