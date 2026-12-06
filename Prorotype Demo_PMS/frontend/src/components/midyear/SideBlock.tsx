import { type ReactNode, useId } from 'react'
import type { Draft } from '@/data/useSideDraft'
import type { MidYear, MyKpi, Side, SideOut } from '@/data/midyear'
import { phaseOf } from '@/data/yearend'
import { levelLabel } from '@/lib/progress'
import { hiddenText, sideState } from '@/lib/review'
import CountedTextarea from '@/components/ds/CountedTextarea'
import FormField from '@/components/ds/FormField'
import Labeled from '@/components/ds/Labeled'
import FileChips from '@/components/midyear/FileChips'
import LevelChip from '@/components/midyear/LevelChip'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

const TITLE: Record<Side, string> = { Employee: 'Tự đánh giá', L1: 'L1 đánh giá' }
const NOTE: Record<Side, string> = { Employee: 'Tự nhận xét', L1: 'Nhận xét' }      // decision 0031 B9

/** A level as a value: its chip and its name at 16 px, the description of that level in the rubric of the KPI under them. */
function LevelValue({ k, code }: { k: MyKpi; code: string | null | undefined }) {
  const lv = code ? k.rubric.find((r) => r.level_code === code) : undefined
  if (!code) return <span className="text-muted-foreground">—</span>
  return (
    <div>
      <div className="flex items-center gap-3"><LevelChip code={code} /><span className="text-base font-semibold">{lv?.label ?? ''}</span></div>
      {lv?.description && <p className="mt-2 text-sm text-muted-foreground">{lv.description}</p>}
    </div>
  )
}

type Frame = { side: Side; title: string; state?: string; invalid?: boolean; children: ReactNode }

/** The block of one side inside the frame of the KPI, laid out like "Final Rating" of sample UI 3 (CR-026 mục F.8): a light
 *  ground, round corners, 20 px inside. Left ~30%: the name of the block and under it its state ("Nháp" / "Đã Submit
 *  12/07/2026"). Right: the values, label above value. On a small screen the two columns stack. The L1 block has a light
 *  violet ground, like the "Manager Rated" status (the one exception of the standard). */
function SideFrame({ side, title, state, invalid, children }: Frame) {
  const ground = side === 'L1' ? 'bg-violet-50 dark:bg-violet-950/40' : 'bg-muted/60'
  return (
    <section aria-label={TITLE[side]} className={`grid gap-5 rounded-xl p-5 md:grid-cols-[30%_minmax(0,1fr)] ${ground} ${invalid ? 'ring-1 ring-destructive/50' : ''}`}>
      <div>
        <h4 className="text-base font-semibold">{title}</h4>
        {state && <p className="mt-1 text-sm text-muted-foreground">{state}</p>}
      </div>
      <div className="min-w-0 space-y-4">{children}</div>
    </section>
  )
}

type ReadProps = { b: MidYear; k: MyKpi; side: Side; data: SideOut | null }

/** A side the reader only looks at (the other side, or both on the tab Mid-Year of menu 3): the level with its description,
 *  the nhận xét and the files (a dash when empty), or the reason it is not shown yet. */
export function SideReadOnly({ b, k, side, data }: ReadProps) {
  return (
    <SideFrame side={side} title={TITLE[side]} state={data ? sideState(b, side) : undefined}>
      {!data
        ? <p className="text-sm text-muted-foreground">{hiddenText(b, side)}</p>
        : (
          <>
            <LevelValue k={k} code={data.level} />
            <Labeled label={NOTE[side]}><p className="text-sm whitespace-pre-wrap">{data.note ?? <span className="text-muted-foreground">—</span>}</p></Labeled>
            <Labeled label="Tài liệu"><FileChips gsId={b.goal_sheet_id} kpi={k.kpi_code} side={side} files={data.files} canAdd={false} onDone={() => undefined} phase={phaseOf(b)} /></Labeled>
          </>
        )}
    </SideFrame>
  )
}

type EditProps = {
  b: MidYear; k: MyKpi; side: Side; edit: Draft; error?: string; canFile: boolean
  onLevel: (v: string) => void; onNote: (v: string) => void; onDone: (b: MidYear) => void
}

/** The side being rated: the select of the level (only levels still on in the rubric, DR-27) and, right under it, the suggested
 *  level as one group ("Mức gợi ý: 3B · Meets Expectations", DR-18); then the nhận xét (required when the level is not the
 *  suggested one; plain text up to 1.000 letters) and the files (BR-46). The numbers are in the grid above, not here.
 *  `edit.level` is what the form shows (the suggestion when the KPI has no level yet, decision 0033 D1). The select is always
 *  controlled ('' = "Chọn mức"): left uncontrolled it kept showing the level picked on the KPI before (CR-030, B3). */
export function SideEditor({ b, k, side, edit, error, canFile, onLevel, onNote, onDone }: EditProps) {
  const id = useId()
  const suggested = edit.hint?.suggested
  const differs = !!edit.level && !!suggested && edit.level !== suggested
  return (
    <SideFrame side={side} title={`${TITLE[side]}${side === 'Employee' ? ' của bạn' : ''}`} state={sideState(b, side)} invalid={!!error}>
      <div className="space-y-2">
        <FormField id={`${id}-l`} label="Mức" required error={error && !edit.level ? error : undefined} note={suggested ? undefined : 'Nhập achievement để có mức gợi ý'}>
          <Select value={edit.level} onValueChange={onLevel}>
            <SelectTrigger id={`${id}-l`} className="w-full" aria-invalid={!!error && !edit.level}><SelectValue placeholder="Chọn mức" /></SelectTrigger>
            <SelectContent>{k.levels.map((c) => <SelectItem key={c} value={c}>{levelLabel(k, c)}</SelectItem>)}</SelectContent>
          </Select>
        </FormField>
        {suggested && <p className="text-sm text-muted-foreground">Mức gợi ý: <span className="font-semibold text-foreground">{levelLabel(k, suggested)}</span></p>}
      </div>
      <FormField id={`${id}-n`} label={NOTE[side]} required={differs} error={error && differs && !edit.note.trim() ? error : undefined}
        note={differs ? `Khác mức gợi ý ${suggested}: ghi lý do (DR-18)` : undefined}>
        <CountedTextarea id={`${id}-n`} max={1000} rows={3} value={edit.note} onChange={(e) => onNote(e.target.value)}
          aria-invalid={differs && !edit.note.trim()} aria-describedby={`${id}-n-msg`} />
      </FormField>
      <Labeled label="Tài liệu">
        <FileChips gsId={b.goal_sheet_id} kpi={k.kpi_code} side={side} files={(side === 'Employee' ? k.self : k.l1)?.files ?? []} canAdd={canFile} onDone={onDone} phase={phaseOf(b)} />
      </Labeled>
    </SideFrame>
  )
}
