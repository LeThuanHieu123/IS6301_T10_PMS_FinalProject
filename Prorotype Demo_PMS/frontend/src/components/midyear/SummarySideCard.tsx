import { useId } from 'react'
import { Save } from 'lucide-react'
import { SUMMARY_BOXES, type MidYear, type Side, type SummarySide } from '@/data/midyear'
import { phaseOf } from '@/data/yearend'
import type { useSummaryDraft } from '@/data/useSummaryDraft'
import { fmtAt } from '@/lib/stamps'
import CountedTextarea from '@/components/ds/CountedTextarea'
import FormField from '@/components/ds/FormField'
import FileChips from '@/components/midyear/FileChips'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'

const LABEL: Record<(typeof SUMMARY_BOXES)[number], string> = {
  achievements: 'Thành tích nổi bật', strengths: 'Điểm mạnh', challenges: 'Khó khăn gặp phải', improvements: 'Cần cải thiện',
  action_plan: 'Kế hoạch nửa cuối năm',
}
const LABEL_YE = { ...LABEL, action_plan: 'Kế hoạch năm tới' }     // BR-47.1: the 5th box at Year-End

type Props = {
  b: MidYear; side: Side; title: string; data: SummarySide | null; hidden: string
  draft: ReturnType<typeof useSummaryDraft> | null     // not null = the reader rates this side now: the boxes are inputs
  canFile: boolean; onSave: () => void; onDone: (b: MidYear) => void
}

/** One side of the tab Tổng kết (BR-47, decision 0027 B7): the five boxes and the files. The side being rated has five text
 *  areas (2 columns on a wide screen, up to 1.000 letters each, none required), the files and "Lưu"; the side only read shows
 *  label / value pairs ("—" when empty) and the files; a side the reader may not see yet shows why. Whoever saved last is
 *  named, "làm thay cho …" when it was a backup (BR-45.2). */
export default function SummarySideCard({ b, side, title, data, hidden, draft, canFile, onSave, onDone }: Props) {
  const id = useId()
  return (
    <Card aria-label={title}>
      <CardContent className="space-y-4">
        <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
          <h3 className="text-base font-semibold">{title}</h3>
          {data?.saved_at && <span className="text-xs text-muted-foreground">
            Lưu {fmtAt(data.saved_at)} · {data.saved_by}{data.on_behalf_of ? ` · Làm thay cho ${data.on_behalf_of}` : ''}</span>}
        </div>
        {!data
          ? <p className="text-sm text-muted-foreground">{hidden}</p>
          : (
            <>
              <div className="grid gap-4 md:grid-cols-2">
                {SUMMARY_BOXES.map((k) => draft
                  ? (
                    <FormField key={k} id={`${id}-${k}`} label={(phaseOf(b) === 'YE' ? LABEL_YE : LABEL)[k]} error={draft.errors[k]}>
                      <CountedTextarea id={`${id}-${k}`} max={1000} rows={4} value={draft.v[k]} onChange={(e) => draft.set(k, e.target.value)}
                        aria-invalid={!!draft.errors[k]} aria-describedby={`${id}-${k}-msg`} />
                    </FormField>
                  )
                  : (
                    <div key={k} className="min-w-0">
                      <div className="text-sm text-muted-foreground">{(phaseOf(b) === 'YE' ? LABEL_YE : LABEL)[k]}</div>
                      <p className="mt-1 text-value whitespace-pre-wrap">{data[k] || <span className="text-muted-foreground">—</span>}</p>
                    </div>
                  ))}
              </div>
              <div>
                <div className="mb-1 text-sm text-muted-foreground">Tài liệu</div>
                <FileChips gsId={b.goal_sheet_id} kpi={null} side={side} files={data.files} canAdd={canFile} onDone={onDone} phase={phaseOf(b)} />
              </div>
              {draft && (
                <div className="flex justify-end">
                  <Button type="button" disabled={draft.busy || !draft.dirty} onClick={onSave}><Save className="size-4" />Lưu</Button>
                </div>
              )}
            </>
          )}
      </CardContent>
    </Card>
  )
}
