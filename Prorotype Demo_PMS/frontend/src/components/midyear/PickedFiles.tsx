import { useEffect, useState } from 'react'
import { Paperclip, X } from 'lucide-react'
import { fileSize, isImageFile } from '@/lib/commentFiles'
import { FOCUS_RING } from '@/lib/focus'

/** The picture of a file chosen but not sent yet; its blob URL is given back when it is dropped or the box closes. */
function Preview({ file }: { file: File }) {
  const [url, setUrl] = useState<string | null>(null)
  useEffect(() => {
    const made = URL.createObjectURL(file)
    setUrl(made)
    return () => URL.revokeObjectURL(made)
  }, [file])
  return url ? <img src={url} alt={file.name} className="size-14 rounded-lg border object-cover" /> : <span className="size-14 rounded-lg border bg-muted" />
}

/** The files chosen for the comment being written (CR-026 mục H): a small picture for an image, a chip for the others, each
 *  with × to take it out before sending. */
export default function PickedFiles({ files, onDrop }: { files: File[]; onDrop: (i: number) => void }) {
  if (files.length === 0) return null
  return (
    <ul aria-label="File đã chọn" className="flex flex-wrap items-center gap-2">
      {files.map((f, i) => (
        <li key={`${f.name}-${i}`} className="relative">
          {isImageFile(f)
            ? <Preview file={f} />
            : <span className="inline-flex h-7 max-w-64 items-center gap-1.5 rounded-full border bg-background pr-8 pl-2.5 text-xs">
                <Paperclip aria-hidden className="size-3.5 shrink-0" /><span className="truncate">{f.name}</span><span className="shrink-0 text-muted-foreground">{fileSize(f.size)}</span>
              </span>}
          <button type="button" aria-label={`Bỏ ${f.name}`} onClick={() => onDrop(i)}
            className={`absolute top-0 right-0 -translate-y-1/3 translate-x-1/3 rounded-full border bg-background p-0.5 hover:text-destructive ${FOCUS_RING}`}>
            <X aria-hidden className="size-3.5" />
          </button>
        </li>
      ))}
    </ul>
  )
}
