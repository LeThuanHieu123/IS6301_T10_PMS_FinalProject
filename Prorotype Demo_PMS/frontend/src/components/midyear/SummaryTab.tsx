import type { MidYear, Side } from '@/data/midyear'
import type { useSummaryDraft } from '@/data/useSummaryDraft'
import { hiddenText } from '@/lib/review'
import { scoreOf } from '@/data/yearend'
import ResultsTable from '@/components/midyear/ResultsTable'
import SummarySideCard from '@/components/midyear/SummarySideCard'
import ScoreSummary from '@/components/yearend/ScoreSummary'

type Props = {
  b: MidYear; editing: Side | null; draft: ReturnType<typeof useSummaryDraft>
  onSave: () => void; onDone: (b: MidYear) => void
}

/** Tab "Tổng kết" (BR-47, decision 0027 B7, decision 0031 B3 - B4): the card "Tự đánh giá" of the employee, the card "L1 đánh
 *  giá" of who rates (with "làm thay cho …" when a backup does), then the table "Kết quả Mid-Year". Which side is open for writing, which is only read and which
 *  is not shown yet all come from the backend (allowed_actions, summary null). Year-End adds the score before normalization once
 *  the L1 submitted (never for the employee, INC-7b). */
export default function SummaryTab({ b, editing, draft, onSave, onDone }: Props) {
  const can = (a: string) => b.allowed_actions.includes(a)
  const rater = b.rater ? `${b.rater.full_name}${b.rater.acting_for ? ` (làm thay cho ${b.rater.acting_for.full_name})` : ''}` : (b.l1 ?? 'chưa có người đánh giá')
  return (
    <div className="space-y-6">
      <SummarySideCard b={b} side="Employee" title="Tự đánh giá" person={b.full_name} data={b.summary.self} hidden={hiddenText(b, 'Employee')}
        draft={editing === 'Employee' ? draft : null} canFile={editing === 'Employee' && can('file_self')} onSave={onSave} onDone={onDone} />
      <SummarySideCard b={b} side="L1" title="L1 đánh giá" person={rater} data={b.summary.l1} hidden={hiddenText(b, 'L1')}
        draft={editing === 'L1' ? draft : null} canFile={editing === 'L1' && can('file_l1')} onSave={onSave} onDone={onDone} />
      <ResultsTable b={b} />
      {scoreOf(b) && <ScoreSummary s={scoreOf(b)!} />}
    </div>
  )
}
