import { useId } from 'react'
import { Label } from '@/components/ui/label'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

export type Opt = { value: string; label: string; disabled?: boolean }

const ALL = '__all__'          // Radix Select has no '' item; '' ("all") is stored as this sentinel inside the control

/** Labelled one-choice field of the filter bars (7.1, 7.2, 8.2, 8.3). '' = "all". Same Select as the forms (CR-010,
 *  standard section 9): no native browser select anywhere, same height (36 px), outline (3 : 1) and disabled look. */
export default function Pick({ label, value, options, onChange, disabled }: { label: string; value: string; options: Opt[]; onChange: (v: string) => void; disabled?: boolean }) {
  const id = useId()
  const toItem = (v: string) => (v === '' ? ALL : v)
  return (
    <div className="flex flex-col gap-1.5">
      <Label htmlFor={id} className="text-xs font-medium text-muted-foreground">{label}</Label>
      <Select value={toItem(value)} disabled={disabled} onValueChange={(v) => onChange(v === ALL ? '' : v)}>
        <SelectTrigger id={id} className="w-full min-w-36"><SelectValue /></SelectTrigger>
        <SelectContent>
          {options.map((o) => <SelectItem key={o.value} value={toItem(o.value)} disabled={o.disabled}>{o.label}</SelectItem>)}
        </SelectContent>
      </Select>
    </div>
  )
}
