import { useRef, useState } from 'react'
import { Paperclip, Upload, X } from 'lucide-react'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { downloadFile, removeFile, uploadFile, type FileOut, type MidYear, type Side } from '@/data/midyear'
import type { Phase } from '@/data/yearend'
import { FOCUS_RING } from '@/lib/focus'
import { Button } from '@/components/ui/button'

type Props = { gsId: string; kpi: string | null; side: Side; files: FileOut[]; canAdd: boolean; onDone: (b: MidYear) => void; phase?: Phase }

const ACCEPT = '.pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.jpg,.jpeg,.png'
const size = (n: number) => (n >= 1024 * 1024 ? `${(n / 1024 / 1024).toFixed(1)} MB` : `${Math.max(1, Math.round(n / 1024))} KB`)

/** Files of one side on one KPI, or (kpi null) on the Tổng kết tab (BR-46, BR-47.2): name chips (click = download), × while the side may still change them, and
 *  "+ Tải file". Type, size and count limits are checked by the backend (BR-46.3), which answers with the reason. */
export default function FileChips({ gsId, kpi, side, files, canAdd, onDone, phase = 'MY' }: Props) {
  const input = useRef<HTMLInputElement>(null)
  const [busy, setBusy] = useState(false)
  const pick = async (file: File | undefined) => {
    if (!file) return
    setBusy(true)
    const { data, error } = await uploadFile(gsId, kpi, side, file, phase)
    setBusy(false)
    if (input.current) input.current.value = ''
    if (error) toast.error(errorText(error))
    else if (data) { toast.success(`Đã tải ${file.name}`); onDone(data) }
  }
  const drop = async (f: FileOut) => {
    const { data, error } = await removeFile(f.id, phase)
    if (error) toast.error(errorText(error))
    else if (data) onDone(data)
  }
  const save = async (f: FileOut) => {
    const err = await downloadFile(f)
    if (err) toast.error(err)
  }
  if (!files.length && !canAdd) return <span className="text-sm text-muted-foreground">—</span>
  return (
    <div className="flex flex-wrap items-center gap-2">
      {files.map((f) => (
        <span key={f.id} className="inline-flex h-7 max-w-full items-center gap-1 rounded-full border bg-muted/40 pl-2.5 text-xs">
          <button type="button" onClick={() => save(f)} title={`${f.name} · ${size(f.size)} · ${f.by}`}
            className={`inline-flex min-w-0 items-center gap-1 rounded-sm hover:text-primary ${FOCUS_RING}`}>
            <Paperclip aria-hidden className="size-3.5 shrink-0" /><span className="truncate">{f.name}</span>
          </button>
          {f.can_remove
            ? <button type="button" aria-label={`Xóa ${f.name}`} onClick={() => drop(f)} className={`rounded-full p-1 hover:text-destructive ${FOCUS_RING}`}><X className="size-3.5" /></button>
            : <span className="pr-1.5" />}
        </span>
      ))}
      {canAdd && (
        <>
          <input ref={input} type="file" accept={ACCEPT} className="hidden" onChange={(e) => pick(e.target.files?.[0])} aria-label={`Tải file lên ${kpi ?? 'Tổng kết'}`} />
          <Button type="button" size="sm" variant="outline" disabled={busy} onClick={() => input.current?.click()}>
            <Upload className="size-3.5" />Tải file
          </Button>
        </>
      )}
    </div>
  )
}
