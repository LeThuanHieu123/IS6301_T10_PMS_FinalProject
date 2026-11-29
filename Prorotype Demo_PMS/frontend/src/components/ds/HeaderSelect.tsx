import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

export type Option = { code: string; name: string }
type Props = {
  label: string                       // name for screen readers; nothing is written outside the box (decision 0024 B1)
  options: Option[]; value: string; onChange: (code: string) => void
  all?: string                        // first item meaning "no filter" (value ''), e.g. "Tất cả campus"
  show?: (o: Option) => string        // text of an option, default its name
}

const ALL = '__all__'                 // Radix Select has no empty value

/** Selector at the top right of a list (bộ lọc chủ đạo, like the sample UI): the box shows the chosen value itself, e.g.
 *  "Appraisal Year 2026", with no title outside. Options come from the backend. */
export default function HeaderSelect({ label, options, value, onChange, all, show = (o) => o.name }: Props) {
  if (!options.length) return null
  return (
    <Select value={value || (all ? ALL : '')} onValueChange={(v) => onChange(v === ALL ? '' : v)}>
      <SelectTrigger aria-label={label} className="min-w-44 font-medium"><SelectValue placeholder={label} /></SelectTrigger>
      <SelectContent align="end">
        {all && <SelectItem value={ALL}>{all}</SelectItem>}
        {options.map((o) => <SelectItem key={o.code} value={o.code} title={o.code}>{show(o)}</SelectItem>)}
      </SelectContent>
    </Select>
  )
}
