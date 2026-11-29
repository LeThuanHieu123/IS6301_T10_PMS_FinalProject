import type { Column } from '@/components/ds/DataTable'
import FormField from '@/components/ds/FormField'
import { Input } from '@/components/ui/input'
import { STAMP_PLACEHOLDER } from '@/lib/field'
import { type Stamp, type Stamped, fmtAt } from '@/lib/stamps'

/** One cell of the Tạo / Cập nhật columns: the date, and under it the time and the person, smaller and grey (fits an
 *  8rem column at 1280 px). */
export function StampCell({ stamp }: { stamp: Stamp | null | undefined }) {
  if (!stamp) return <span className="text-muted-foreground">—</span>
  const [day, time] = fmtAt(stamp.at).split(' ')
  return (
    <div className="min-w-0" title={`${fmtAt(stamp.at)} · ${stamp.name}`}>
      <div className="tabular-nums">{day}</div>
      <div className="text-xs text-muted-foreground"><span className="tabular-nums">{time}</span> · {stamp.name}</div>
    </div>
  )
}

/** The Tạo and Cập nhật columns of every list, just before Status (CR-015 mục 3, CR-016 mục 2). `of` picks the stamped
 *  record of a row (2.1: the KRA of a group); `parts` = ['updated'] for 8.4. */
export function stampColumns<T>(of: (r: T) => Stamped = (r) => r as Stamped, parts: ('created' | 'updated')[] = ['created', 'updated']): Column<T>[] {
  return parts.map((p) => ({ key: p, header: p === 'created' ? 'Tạo' : 'Cập nhật', width: '8rem', cell: (r: T) => <StampCell stamp={of(r)[p]} /> }))
}

/** Người / thời gian tạo, cập nhật in a form: read-only fields like the code (written by the system on save). */
export function StampFields({ value, idPrefix, parts = ['created', 'updated'] }: { value?: Stamped | null; idPrefix: string; parts?: ('created' | 'updated')[] }) {
  const field = (p: 'created' | 'updated', kind: 'by' | 'at') => {
    const id = `${idPrefix}-${p}-${kind}`
    const s = value?.[p]
    const label = `${kind === 'by' ? 'Người' : 'Thời gian'} ${p === 'created' ? 'tạo' : 'cập nhật'}`
    return (
      <FormField key={id} id={id} label={label}>
        <Input id={id} disabled value={s ? (kind === 'by' ? s.name : fmtAt(s.at)) : ''} placeholder={STAMP_PLACEHOLDER} />
      </FormField>
    )
  }
  return <div className="grid gap-4 sm:grid-cols-2">{parts.flatMap((p) => [field(p, 'by'), field(p, 'at')])}</div>
}
