import { useId } from 'react'
import type { Draft } from '@/data/useSideDraft'
import type { MidYear, MyKpi, Side } from '@/data/midyear'
import { num } from '@/lib/progress'
import { hiddenShort } from '@/lib/review'
import FormField from '@/components/ds/FormField'
import Labeled from '@/components/ds/Labeled'
import { Input } from '@/components/ui/input'

type Props = { b: MidYear; k: MyKpi; editing: Side | null; edit: Draft | null; error?: string; onAchievement: (v: string) => void }

const LABEL: Record<Side, string> = { Employee: 'Achievement (Emp.)', L1: 'Achievement (Manager)' }

/** Target | Achievement (Emp.) | Achievement (Manager), the label above each value (CR-026 mục F.5). The box of the side being
 *  rated is an input; a side the reader may not see yet says why ("L1 chưa đánh giá" for the employee, BR-36.7). */
export default function KpiNumbers({ b, k, editing, edit, error, onAchievement }: Props) {
  const id = useId()
  const unit = k.unit ? ` ${k.unit}` : ''
  const box = (side: Side) => {
    const data = side === 'Employee' ? k.self : k.l1
    if (editing === side && edit) {
      return (
        <FormField id={`${id}-${side}`} label={LABEL[side]} required error={error && edit.achievement.trim() === '' ? error : undefined}
          note={k.auto_rating === 'Y' ? 'Số đồng bộ từ hệ thống nguồn, sửa được' : undefined}>
          <Input id={`${id}-${side}`} inputMode="decimal" value={edit.achievement} onChange={(e) => onAchievement(e.target.value)} placeholder={k.unit ?? ''}
            aria-invalid={!!error && edit.achievement.trim() === ''} aria-describedby={`${id}-${side}-msg`} />
        </FormField>
      )
    }
    const text = !data ? <span className="text-sm text-muted-foreground">{hiddenShort(b, side)}</span>
      : data.achievement === null ? <span className="text-muted-foreground">—</span> : <span className="tabular-nums">{num(data.achievement)}{unit}</span>
    return <Labeled label={LABEL[side]}>{text}</Labeled>
  }
  return (
    <div className="grid gap-5 sm:grid-cols-3">
      <Labeled label="Target"><span className="tabular-nums">{num(k.target)}{unit}</span></Labeled>
      {box('Employee')}
      {box('L1')}
    </div>
  )
}
