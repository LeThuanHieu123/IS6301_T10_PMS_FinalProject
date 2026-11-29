import { useState } from 'react'
import { Send } from 'lucide-react'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { addComment, type CommentOut, type MidYear } from '@/data/midyear'
import { fmtAt } from '@/lib/stamps'
import CountedTextarea from '@/components/ds/CountedTextarea'
import { Button } from '@/components/ui/button'

type Props = { gsId: string; kpi: string | null; items: CommentOut[]; canWrite: boolean; onDone: (b: MidYear) => void; label: string }

/** Comment Mid-Year as a conversation (docx 4.7 "dạng hội thoại", BR-16): who, role ("Làm thay cho …" for a backup),
 *  when, plain text (decision 0026 B3). No edit, no delete, no Yes / No. The box shows only while comments are open. */
export default function CommentThread({ gsId, kpi, items, canWrite, onDone, label }: Props) {
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const send = async () => {
    setBusy(true)
    const { data, error } = await addComment(gsId, text, kpi)
    setBusy(false)
    if (error) toast.error(errorText(error))
    else if (data) { setText(''); onDone(data) }
  }
  return (
    <div className="space-y-3">
      {items.length === 0 && <p className="text-sm text-muted-foreground">—</p>}
      <ol className="space-y-2" aria-label={label}>
        {items.map((c) => (
          <li key={c.id} className={`rounded-lg border px-3 py-2 text-sm ${c.mine ? 'border-primary/20 bg-primary/5' : 'bg-muted/40'}`}>
            <div className="flex flex-wrap items-baseline gap-x-2 text-xs text-muted-foreground">
              <span className="font-medium text-foreground">{c.author}</span>
              <span>{c.role}{c.acting_for ? ` · Làm thay cho ${c.acting_for}` : ''}</span>
              <span className="ml-auto tabular-nums">{fmtAt(c.at)}</span>
            </div>
            <p className="mt-1 whitespace-pre-wrap">{c.content}</p>
          </li>
        ))}
      </ol>
      {canWrite && (
        <div className="flex items-end gap-2">
          <div className="flex-1">
            <CountedTextarea max={1000} rows={2} value={text} onChange={(e) => setText(e.target.value)} placeholder="Viết comment…"
              aria-label={`Viết ${label.toLowerCase()}`} />
          </div>
          <Button type="button" disabled={busy || !text.trim()} onClick={send}><Send className="size-4" />Gửi</Button>
        </div>
      )}
    </div>
  )
}
