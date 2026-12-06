import { useId } from 'react'
import { Save } from 'lucide-react'
import { SUMMARY_BOXES, type MidYear, type Side, type SummarySide } from '@/data/midyear'
import { phaseOf } from '@/data/yearend'
import type { useSummaryDraft } from '@/data/useSummaryDraft'
import { initials } from '@/lib/format'
import { sideState } from '@/lib/review'
import { fmtAt } from '@/lib/stamps'
import FileChips from '@/components/midyear/FileChips'
import SummaryField from '@/components/midyear/SummaryField'
import { Avatar, AvatarFallback } from '@/components/ui/avatar'
import { Button } from '@/components/ui/button'

const ACCENT: Record<Side, string> = { Employee: 'bg-tertiary', L1: 'bg-violet-500' }   // L1 = the violet of "Manager Rated" (the one exception)

type Props = {
  b: MidYear; side: Side; title: string; person: string; data: SummarySide | null; hidden: string
  draft: ReturnType<typeof useSummaryDraft> | null     // not null = the reader rates this side now: the boxes are inputs
  canFile: boolean; onSave: () => void; onDone: (b: MidYear) => void
}

/** One side of the tab Tổng kết (BR-47; decision 0031 B2 - B4). Head: a colour bar (like the sample UI), the avatar, the title
 *  and the person, on the right the state ("Nháp" / "Đã Submit dd/mm/yyyy") and "Đã điền n / 5 nhận xét". Body: the five boxes, each
 *  on its own line (`SummaryField`), required for the Submit, then the files and who saved last ("làm thay cho …" for a
 *  backup, BR-45.2), and "Lưu" (a draft, never off: decision 0033 B3) for the side being rated. A side the reader may not see
 *  yet shows why. */
export default function SummarySideCard({ b, side, title, person, data, hidden, draft, canFile, onSave, onDone }: Props) {
  const id = useId()
  const values = draft ? draft.v : data
  const ye = phaseOf(b) === 'YE'                           // Year-End: the 5th is Kế hoạch năm tới, all five required (BR-47.5)
  const filled = values ? SUMMARY_BOXES.filter((k) => values[k].trim() !== '').length : 0
  return (
    <section aria-label={title} className="overflow-hidden rounded-xl border bg-card">
      <header className="flex flex-wrap items-center gap-x-4 gap-y-2 border-b px-6 py-4">
        <span aria-hidden className={`h-9 w-1 rounded-full ${ACCENT[side]}`} />
        <Avatar aria-hidden><AvatarFallback className="bg-secondary text-xs font-semibold text-secondary-foreground">{initials(person)}</AvatarFallback></Avatar>
        <div className="min-w-0 flex-1">
          <h3 className="text-base font-semibold">{title}</h3>
          <p className="truncate text-sm text-muted-foreground">{person}</p>
        </div>
        {data && (
          <div className="text-right text-sm">
            <p className="font-medium">{sideState(b, side)}</p>
            <p className={filled < SUMMARY_BOXES.length && draft ? 'text-destructive' : 'text-muted-foreground'}>Đã điền {filled} / {SUMMARY_BOXES.length} nhận xét</p>
          </div>
        )}
      </header>
      <div className="space-y-6 px-6 py-5">
        {!data
          ? <p className="text-sm text-muted-foreground">{hidden}</p>
          : (
            <>
              {SUMMARY_BOXES.map((k) => (
                <SummaryField key={k} id={`${id}-${k}`} box={k} value={values![k]} error={draft?.errors[k]}
                  onChange={draft ? (text) => draft.set(k, text) : undefined} yearEnd={ye} />
              ))}
              <div className="pl-[3.25rem]">
                <div className="mb-1.5 text-sm text-muted-foreground">Tài liệu</div>
                <FileChips gsId={b.goal_sheet_id} kpi={null} side={side} files={data.files} canAdd={canFile} onDone={onDone} phase={phaseOf(b)} />
              </div>
              <div className="flex flex-wrap items-center justify-between gap-3 border-t pt-4">
                <p className="text-sm text-muted-foreground">
                  {data.saved_at ? `Lưu lần cuối ${fmtAt(data.saved_at)} bởi ${data.saved_by}${data.on_behalf_of ? ` (làm thay cho ${data.on_behalf_of})` : ''}` : 'Chưa lưu lần nào'}
                </p>
                {draft && <Button type="button" disabled={draft.busy} onClick={onSave}><Save className="size-4" />Lưu</Button>}
              </div>
            </>
          )}
      </div>
    </section>
  )
}
