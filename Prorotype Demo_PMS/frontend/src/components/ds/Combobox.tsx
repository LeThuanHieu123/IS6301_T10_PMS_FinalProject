import { type KeyboardEvent, type ReactNode, useState } from 'react'
import { ChevronDown, Search } from 'lucide-react'
import { fold } from '@/lib/format'
import { FIELD_TRIGGER } from '@/lib/field'
import { Button } from '@/components/ui/button'
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/popover'

export type ComboOpt = { value: string; label: string; sub?: string }
type Props = {
  id: string                       // also the FormField id: the label is `${id}-label`
  options: ComboOpt[]
  value: string
  onChange: (v: string) => void
  placeholder?: string
  searchLabel: string
  empty?: string
  invalid?: boolean
  describedBy?: string
  button?: ReactNode                // trigger drawn as an outline button with this content ("+ Thêm KRA"); picking adds
}

/** Pick one value from a long list (standard section 9), e.g. the employee of a new account: same field as Select,
 *  with a search box on top of the list. Arrow keys move, Enter picks, Esc closes. With `button` the closed control is an
 *  outline button (an "add" picker under a list of rows, CR-014). */
export default function Combobox({ id, options, value, onChange, placeholder = 'Chọn…', searchLabel, empty = 'Không có kết quả', invalid, describedBy, button }: Props) {
  const [open, setOpen] = useState(false)
  const [q, setQ] = useState('')
  const [active, setActive] = useState(0)
  const s = fold(q.trim())
  const rows = options.filter((o) => !s || fold(`${o.label} ${o.sub ?? ''}`).includes(s))
  const chosen = options.find((o) => o.value === value)
  const pick = (v: string) => { onChange(v); setOpen(false); setQ('') }
  const keys = (e: KeyboardEvent) => {
    if (e.key === 'ArrowDown') { e.preventDefault(); setActive((i) => Math.min(i + 1, rows.length - 1)) }
    if (e.key === 'ArrowUp') { e.preventDefault(); setActive((i) => Math.max(i - 1, 0)) }
    if (e.key === 'Enter' && rows[active]) { e.preventDefault(); pick(rows[active].value) }
  }
  return (
    <Popover open={open} onOpenChange={(o) => { setOpen(o); setActive(0) }}>
      <PopoverTrigger asChild>
        {button ? <Button id={id} variant="outline" aria-describedby={describedBy}>{button}</Button> : <button id={id} type="button" className={FIELD_TRIGGER} aria-labelledby={`${id}-label ${id}-value`}
          aria-invalid={invalid || undefined} aria-describedby={describedBy}>
          <span id={`${id}-value`} className={`truncate ${chosen ? '' : 'text-muted-foreground'}`}>{chosen ? chosen.label : placeholder}</span>
          <ChevronDown aria-hidden className="size-4 shrink-0 opacity-60" />
        </button>}
      </PopoverTrigger>
      <PopoverContent align="start" className="w-(--radix-popover-trigger-width) min-w-80 gap-1 p-1">
        <div className="flex items-center gap-2 border-b px-2 pb-1">
          <Search aria-hidden className="size-4 text-muted-foreground" />
          <input autoFocus aria-label={searchLabel} aria-controls={`${id}-list`} placeholder={searchLabel} value={q} onKeyDown={keys}
            onChange={(e) => { setQ(e.target.value); setActive(0) }} className="h-8 w-full bg-transparent text-sm outline-none placeholder:text-muted-foreground" />
        </div>
        <ul id={`${id}-list`} role="listbox" aria-label={searchLabel} className="max-h-64 overflow-y-auto">
          {rows.length === 0 && <li className="px-2 py-1.5 text-sm text-muted-foreground">{empty}</li>}
          {rows.map((o, i) => (
            <li key={o.value} role="option" aria-selected={o.value === value} onMouseEnter={() => setActive(i)} onClick={() => pick(o.value)}
              className={`cursor-pointer rounded-md px-2 py-1.5 text-sm ${i === active ? 'bg-accent text-accent-foreground' : ''}`}>
              <div className="font-medium">{o.label}</div>
              {o.sub && <div className="text-xs text-muted-foreground">{o.sub}</div>}
            </li>
          ))}
        </ul>
      </PopoverContent>
    </Popover>
  )
}
