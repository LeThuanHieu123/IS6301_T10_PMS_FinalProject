import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

type Props = {
  label: string
  selected?: string
  options: { value: string; label: string }[]
  onChange: (value: string) => void
  empty?: string
}

export default function DashboardSelect({ label, selected, options, onChange, empty }: Props) {
  return (
    <label className="grid min-w-0 gap-1 text-sm font-medium">
      {label}
      <Select value={selected ?? '__all'} onValueChange={(value) => onChange(value === '__all' ? '' : value)}>
        <SelectTrigger className="w-full" aria-label={label}><SelectValue placeholder={empty ?? label} /></SelectTrigger>
        <SelectContent>
          {empty && <SelectItem value="__all">{empty}</SelectItem>}
          {options.map((o) => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}
        </SelectContent>
      </Select>
    </label>
  )
}
