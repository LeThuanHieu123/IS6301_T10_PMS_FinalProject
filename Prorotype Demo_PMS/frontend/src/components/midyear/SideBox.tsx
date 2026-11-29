import { useId } from 'react'
import type { Draft } from '@/data/useSideDraft'
import type { MidYear, MyKpi, Side, SideOut } from '@/data/midyear'
import { levelLabel, num, progressText } from '@/lib/progress'
import CountedTextarea from '@/components/ds/CountedTextarea'
import FormField from '@/components/ds/FormField'
import FileChips from '@/components/midyear/FileChips'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

type Props = {
  gsId: string; k: MyKpi; side: Side; data: SideOut | null; hidden: string
  edit: Draft | null; error?: string; canFile: boolean; onDone: (b: MidYear) => void
  onAchievement: (v: string) => void; onLevel: (v: string) => void; onNote: (v: string) => void
}

const TITLE: Record<Side, string> = { Employee: 'Nhân viên tự đánh giá', L1: 'L1 chấm' }
const BOX: Record<Side, string> = { Employee: 'Achievement (Emp.)', L1: 'Achievement (Manager)' }

function Value({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="min-w-0">
      <div className="text-sm text-muted-foreground">{label}</div>
      <div className="mt-1 text-value text-foreground">{children}</div>
    </div>
  )
}

/** One side of a KPI at Mid-Year (BR-17.3): the achievement box, its progress / milestone line and the suggested level
 *  (from the backend), the level picked (only levels still on, DR-27), the nhận xét (required when the level differs
 *  from the suggestion, DR-18; plain text, decision 0026 B3) and the files of this side (BR-46). A side the viewer may
 *  not see yet shows only `hidden` (the employee's L1 column: "Hiện sau khi công bố", BR-36.7). */
export default function SideBox({ gsId, k, side, data, hidden, edit, error, canFile, onDone, onAchievement, onLevel, onNote }: Props) {
  const id = useId()
  if (!data && !edit) {
    return (
      <section className="space-y-2 rounded-lg border border-dashed p-4" aria-label={TITLE[side]}>
        <h4 className="text-sm font-semibold">{TITLE[side]}</h4>
        <Value label={BOX[side]}><span className="text-muted-foreground">{hidden}</span></Value>
      </section>
    )
  }
  const hint = edit ? edit.hint : data
  const ach = edit ? (edit.achievement.trim() === '' ? null : Number(edit.achievement)) : data?.achievement
  const level = edit ? edit.level : data?.level
  const differs = !!level && !!hint?.suggested && level !== hint.suggested
  return (
    <section className={`space-y-3 rounded-lg border p-4 ${error ? 'border-destructive/50' : ''}`} aria-label={TITLE[side]}>
      <h4 className="text-sm font-semibold">{TITLE[side]}</h4>
      {edit
        ? <FormField id={`${id}-a`} label={BOX[side]} required error={error}
            note={k.auto_rating === 'Y' ? 'Số đồng bộ từ hệ thống nguồn, sửa được' : undefined}>
            <Input id={`${id}-a`} inputMode="decimal" value={edit.achievement} onChange={(e) => onAchievement(e.target.value)}
              aria-invalid={!!error} aria-describedby={`${id}-a-msg`} placeholder={k.unit ?? ''} />
          </FormField>
        : <Value label={BOX[side]}>{ach === null || ach === undefined ? '—' : <span className="tabular-nums">{num(ach)}{k.unit ? ` ${k.unit}` : ''}</span>}</Value>}
      <p className="text-sm text-muted-foreground">
        {hint ? progressText(k, hint, ach) : '—'}
        {hint?.suggested && <> · Gợi ý: <span className="font-semibold text-foreground">{hint.suggested}</span></>}
      </p>
      {edit
        ? <FormField id={`${id}-l`} label="Mức" required>
            <Select value={edit.level || undefined} onValueChange={onLevel}>
              <SelectTrigger id={`${id}-l`} className="w-full"><SelectValue placeholder="Chọn mức" /></SelectTrigger>
              <SelectContent>{k.levels.map((c) => <SelectItem key={c} value={c}>{levelLabel(k, c)}</SelectItem>)}</SelectContent>
            </Select>
          </FormField>
        : <Value label="Mức">{levelLabel(k, level)}</Value>}
      {edit
        ? <FormField id={`${id}-n`} label="Nhận xét" required={differs}
            note={differs ? `Khác mức gợi ý ${hint?.suggested}: ghi lý do (DR-18)` : undefined}>
            <CountedTextarea id={`${id}-n`} max={1000} rows={2} value={edit.note} onChange={(e) => onNote(e.target.value)}
              aria-invalid={differs && !edit.note.trim()} />
          </FormField>
        : <Value label="Nhận xét">{data?.note ? <span className="whitespace-pre-wrap">{data.note}</span> : <span className="text-muted-foreground">—</span>}</Value>}
      <Value label="Tài liệu">
        <FileChips gsId={gsId} kpi={k.kpi_code} side={side} files={data?.files ?? []} canAdd={canFile} onDone={onDone} />
      </Value>
    </section>
  )
}
