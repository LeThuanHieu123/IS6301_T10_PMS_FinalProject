import type { ComponentProps } from 'react'
import { Textarea } from '@/components/ui/textarea'

type Props = Omit<ComponentProps<typeof Textarea>, 'maxLength'> & { max: number }

/** A text area with its limit counted in the bottom right corner ("0 / 1500"), like the sample UI (CR-014 mục 4). The
 *  limit is the field length of Data_Dictionary (or of physical_overrides for a prototype field). */
export default function CountedTextarea({ max, value, className, ...rest }: Props) {
  const n = String(value ?? '').length
  return (
    <div className="relative">
      <Textarea {...rest} value={value} maxLength={max} className={`pb-7 ${className ?? ''}`} />
      <span aria-hidden className="pointer-events-none absolute right-3 bottom-2 text-xs text-muted-foreground tabular-nums">{n} / {max}</span>
    </div>
  )
}
