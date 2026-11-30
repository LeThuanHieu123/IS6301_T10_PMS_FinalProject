import { useRef, useState } from 'react'
import { ImagePlus, Paperclip, Send, X } from 'lucide-react'
import { ACCEPT_FILES, ACCEPT_IMAGES, addFiles, MAX_FILES } from '@/lib/commentFiles'
import { FOCUS_RING } from '@/lib/focus'
import { initials } from '@/lib/format'
import { useAuth } from '@/data/auth'
import CountedTextarea from '@/components/ds/CountedTextarea'
import PickedFiles from '@/components/midyear/PickedFiles'
import { Avatar, AvatarFallback } from '@/components/ui/avatar'
import { Button } from '@/components/ui/button'

type Props = {
  placeholder: string
  label: string
  onSend: (text: string, files: File[]) => Promise<boolean>
  hint?: string
  autoFocus?: boolean
  replyingTo?: string                              // "Đang trả lời <tên> ×": the box of a reply says who it answers
  onCancel?: () => void
}

/** The box where a comment or a reply is written (docx 4.7, decision 0027 B8, CR-026 mục H): the writer's avatar; the text area
 *  that grows with the text (up to 1.000 letters, BR-16.1); the buttons "Ảnh" (JPG / PNG) and "Tệp" (every type of BR-46.3)
 *  with the count "2/5 file"; the files chosen as small pictures or chips with × to drop them; "Gửi". A comment needs text or
 *  at least one file (BR-16.7). The page checks the number, size and type of each file at once and says why one is refused,
 *  like the backend does (which still checks). Ctrl / Cmd + Enter sends too. `onSend` says whether it went through; only then
 *  the box is emptied. */
export default function CommentComposer({ placeholder, label, onSend, hint, autoFocus, replyingTo, onCancel }: Props) {
  const me = useAuth().me
  const [text, setText] = useState('')
  const [files, setFiles] = useState<File[]>([])
  const [problems, setProblems] = useState<string[]>([])
  const [busy, setBusy] = useState(false)
  const photo = useRef<HTMLInputElement>(null)
  const any = useRef<HTMLInputElement>(null)
  const ready = !busy && (text.trim() !== '' || files.length > 0)
  const send = async () => {
    if (!ready) return
    setBusy(true)
    const ok = await onSend(text.trim(), files)
    setBusy(false)
    if (ok) { setText(''); setFiles([]); setProblems([]) }
  }
  const pick = (list: FileList | null, images: boolean) => {
    const got = addFiles(files, [...(list ?? [])], images)
    setFiles(got.files)
    setProblems(got.problems)
    if (photo.current) photo.current.value = ''
    if (any.current) any.current.value = ''
  }
  const grow = (e: HTMLTextAreaElement) => { e.style.height = 'auto'; e.style.height = `${Math.min(e.scrollHeight, 160)}px` }
  return (
    <div className="space-y-1">
      <div className="flex items-start gap-2.5">
        <Avatar aria-hidden className="mt-1"><AvatarFallback className="bg-secondary text-xs font-semibold text-secondary-foreground">{initials(me?.full_name)}</AvatarFallback></Avatar>
        <div className="min-w-0 flex-1 space-y-2">
          {replyingTo && (
            <p className="flex items-center gap-1 text-xs text-muted-foreground">Đang trả lời <span className="font-semibold text-foreground">{replyingTo}</span>
              {onCancel && <button type="button" aria-label="Bỏ trả lời" onClick={onCancel} className={`rounded-sm p-0.5 hover:text-foreground ${FOCUS_RING}`}><X aria-hidden className="size-3.5" /></button>}
            </p>
          )}
          <CountedTextarea max={1000} rows={1} value={text} placeholder={placeholder} aria-label={label} autoFocus={autoFocus} className="min-h-10 resize-none rounded-2xl"
            onChange={(e) => { setText(e.target.value); grow(e.target) }}
            onKeyDown={(e) => { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); void send() } }} />
          <PickedFiles files={files} onDrop={(i) => { setFiles(files.filter((_, at) => at !== i)); setProblems([]) }} />
          {problems.length > 0 && <ul role="alert" className="space-y-0.5 text-xs text-destructive">{problems.map((p) => <li key={p}>{p}</li>)}</ul>}
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-1">
              <input ref={photo} type="file" accept={ACCEPT_IMAGES} multiple hidden aria-label={`Chọn ảnh: ${label}`} onChange={(e) => pick(e.target.files, true)} />
              <input ref={any} type="file" accept={ACCEPT_FILES} multiple hidden aria-label={`Chọn tệp: ${label}`} onChange={(e) => pick(e.target.files, false)} />
              <Button type="button" size="sm" variant="ghost" disabled={busy} onClick={() => photo.current?.click()}><ImagePlus className="size-4" />Ảnh</Button>
              <Button type="button" size="sm" variant="ghost" disabled={busy} onClick={() => any.current?.click()}><Paperclip className="size-4" />Tệp</Button>
              {files.length > 0 && <span className="pl-1 text-xs text-muted-foreground tabular-nums">{files.length}/{MAX_FILES} file</span>}
            </div>
            <Button type="button" disabled={!ready} onClick={send} aria-label={`Gửi: ${label}`}><Send className="size-4" />Gửi</Button>
          </div>
        </div>
      </div>
      {hint && <p className="pl-[42px] text-xs text-muted-foreground">{hint}</p>}
    </div>
  )
}
