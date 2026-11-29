import type { LevelIn } from '@/data/templates'
import { amount } from '@/lib/rubric'
import { Input } from '@/components/ui/input'
import { Switch } from '@/components/ui/switch'
import { Textarea } from '@/components/ui/textarea'

type Props = {
  levels: LevelIn[]
  onChange: (levels: LevelIn[]) => void
  progressType: string
  unit?: string | null
  errors: Record<string, string>
}

/** The 10 levels of a rubric as inputs (BR-08.1): Enable Rating, `from` (included), `to` shown as a disabled field
 *  that always equals the `from` of the level above (1A: no upper bound; 5B: no lower bound), description.
 *  Each reason of a refused save (level.<code>.<field>) shows under its input. */
export default function RubricLevels({ levels, onChange, progressType, unit, errors }: Props) {
  const set = (i: number, patch: Partial<LevelIn>) => onChange(levels.map((lv, j) => (j === i ? { ...lv, ...patch } : lv)))
  const suffix = progressType === 'Number' ? (unit ?? '') : '%'
  const toOf = (i: number) => {
    const above = levels[i - 1]?.range_from
    return i === 0 || above === null || above === undefined || above === '' ? '' : amount(Number(above), progressType, unit)
  }
  return (
    <div className="space-y-2">
      <div className="grid grid-cols-[4rem_5rem_9rem_9rem_1fr] gap-2 px-1 text-xs font-medium text-muted-foreground">
        <span>Mức</span><span>Bật</span><span>From ({suffix}, tính cả)</span><span>To (không tính)</span><span>Description</span>
      </div>
      {levels.map((lv, i) => {
        const err = (f: string) => errors[`level.${lv.level_code}.${f}`]
        const last = i === levels.length - 1
        return (
          <div key={lv.level_code} className="grid grid-cols-[4rem_5rem_9rem_9rem_1fr] items-start gap-2 rounded-lg px-1 py-1 odd:bg-muted/50">
            <span className="pt-2 font-semibold">{lv.level_code}</span>
            <div className="pt-1.5">
              <Switch aria-label={`Enable Rating ${lv.level_code}`} checked={lv.enabled !== false}
                onCheckedChange={(on) => set(i, { enabled: on })} />
              {err('enabled') && <p className="mt-1 text-xs text-destructive">{err('enabled')}</p>}
            </div>
            <div>
              <Input type="number" step="any" aria-label={`From ${lv.level_code}`} disabled={last} aria-invalid={!!err('range_from')}
                value={last ? '' : lv.range_from ?? ''} placeholder={last ? 'Không giới hạn' : ''}
                onChange={(e) => set(i, { range_from: e.target.value === '' ? null : Number(e.target.value) })} />
              {err('range_from') && <p className="mt-1 text-xs text-destructive">{err('range_from')}</p>}
            </div>
            <Input disabled aria-label={`To ${lv.level_code}`} value={toOf(i)} placeholder={i === 0 ? 'Không giới hạn' : 'Theo from mức trên'} />
            <div>
              <Textarea rows={2} aria-label={`Description ${lv.level_code}`} maxLength={500} aria-invalid={!!err('description')}
                value={lv.description ?? ''} onChange={(e) => set(i, { description: e.target.value })} />
              {err('description') && <p className="mt-1 text-xs text-destructive">{err('description')}</p>}
            </div>
          </div>
        )
      })}
    </div>
  )
}
