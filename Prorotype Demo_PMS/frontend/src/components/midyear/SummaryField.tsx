import { BicepsFlexed, CalendarCheck, Mountain, TrendingUp, Trophy, type LucideIcon } from 'lucide-react'
import { SUMMARY_BOXES } from '@/data/midyear'
import CountedTextarea from '@/components/ds/CountedTextarea'
import FormField from '@/components/ds/FormField'

export type Box = (typeof SUMMARY_BOXES)[number]

export const BOX_LABEL: Record<Box, string> = {
  achievements: 'Thành tích nổi bật', strengths: 'Điểm mạnh', challenges: 'Khó khăn gặp phải', improvements: 'Cần cải thiện',
  action_plan: 'Kế hoạch nửa cuối năm',
}
const LABEL_YE: Record<Box, string> = { ...BOX_LABEL, action_plan: 'Kế hoạch năm tới' }     // BR-47.1: the 5th box at Year-End
const ICON: Record<Box, LucideIcon> = {
  achievements: Trophy, strengths: BicepsFlexed, challenges: Mountain, improvements: TrendingUp, action_plan: CalendarCheck,
}

type Props = {
  id: string; box: Box
  value: string
  /** Given = the box is typed now (a required text area, decision 0031 B2); left out = it is only read. */
  onChange?: (text: string) => void
  error?: string
  /** Year-End (PR #3): the 5th box is "Kế hoạch năm tới" and no box is marked required (BR-47.5 not built yet). */
  yearEnd?: boolean
}

/** One box of the tab Tổng kết on its own line (decision 0031 B3, B4; sample UI 7 - 8): a small Indigo tile with the icon of
 *  the box, then the label above the value. Typed: a required text area of up to 1.000 letters with its counter and the red
 *  reason under it. Read: the text on a light ground, keeping its line breaks, "—" when empty. */
export default function SummaryField({ id, box, value, onChange, error, yearEnd = false }: Props) {
  const Icon = ICON[box]
  const label = (yearEnd ? LABEL_YE : BOX_LABEL)[box]
  return (
    <div className="grid grid-cols-[2.25rem_minmax(0,1fr)] gap-x-4">
      <span aria-hidden className="mt-0.5 flex size-9 items-center justify-center rounded-lg bg-tertiary/10 text-tertiary"><Icon className="size-[18px]" /></span>
      {onChange
        ? (
          <FormField id={id} label={label} required={!yearEnd} error={error}>
            <CountedTextarea id={id} max={1000} rows={3} value={value} onChange={(e) => onChange(e.target.value)} required={!yearEnd}
              aria-invalid={!!error} aria-describedby={`${id}-msg`} />
          </FormField>
        )
        : (
          <div className="min-w-0">
            <div className="text-sm text-muted-foreground">{label}</div>
            <p className="mt-1.5 rounded-lg bg-muted/50 px-4 py-3 text-value whitespace-pre-wrap">{value.trim() ? value : <span className="text-muted-foreground">—</span>}</p>
          </div>
        )}
    </div>
  )
}
