import type { ComponentProps } from 'react'
import { Search } from 'lucide-react'
import { Input } from '@/components/ui/input'

type Props = Omit<ComponentProps<'input'>, 'value' | 'onChange'> & {
  value: string
  onChange: (v: string) => void
  placeholder: string
  label: string
  width?: string
}

/** Search box of every list screen (CR-008 round 5): magnifier icon, same height as buttons, a visible placeholder
 *  that says what can be searched and an aria-label for screen readers. Goes in FilterBar's `search` slot. */
export default function SearchBox({ value, onChange, placeholder, label, width = 'w-80', ...rest }: Props) {
  return (
    <div className={`relative max-w-full ${width}`}>
      <Search aria-hidden className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
      <Input {...rest} className="pl-9" placeholder={placeholder} aria-label={label} value={value} onChange={(e) => onChange(e.target.value)} />
    </div>
  )
}
