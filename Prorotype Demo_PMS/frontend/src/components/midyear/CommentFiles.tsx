import { useState } from 'react'
import { Paperclip } from 'lucide-react'
import { toast } from 'sonner'
import { downloadCommentFile, useBlobUrl, type CommentFileOut } from '@/data/commentFiles'
import { FOCUS_RING } from '@/lib/focus'
import { fileSize } from '@/lib/commentFiles'
import { Dialog, DialogBody, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog'

/** A small picture inside a comment (JPG / PNG, BR-16.7): at most 160 px high; a click opens it big in a dialog. The picture is
 *  fetched with the token and shown from a blob URL, which `useBlobUrl` gives back when the picture leaves the page. */
function ImageThumb({ f }: { f: CommentFileOut }) {
  const url = useBlobUrl(f.id)
  const [big, setBig] = useState(false)
  if (!url) return <span className="inline-flex h-24 w-32 items-center justify-center rounded-lg border bg-muted px-2 text-center text-xs break-all text-muted-foreground">{f.file_name}</span>
  return (
    <>
      <button type="button" onClick={() => setBig(true)} aria-label={`Xem ảnh ${f.file_name}`} className={`overflow-hidden rounded-lg border ${FOCUS_RING}`}>
        <img src={url} alt={f.file_name} className="block max-h-40 max-w-full object-cover" />
      </button>
      <Dialog open={big} onOpenChange={setBig}>
        <DialogContent className="sm:max-w-4xl">
          <DialogHeader>
            <DialogTitle className="truncate">{f.file_name}</DialogTitle>
            <DialogDescription className="sr-only">Ảnh trong comment, {fileSize(f.size_bytes)}</DialogDescription>
          </DialogHeader>
          <DialogBody><img src={url} alt={f.file_name} className="mx-auto max-h-[70vh] max-w-full rounded-lg object-contain" /></DialogBody>
        </DialogContent>
      </Dialog>
    </>
  )
}

/** A file that is not a picture: a chip that downloads it (the request carries the token). */
function FileChip({ f }: { f: CommentFileOut }) {
  const save = async () => {
    const err = await downloadCommentFile(f)
    if (err) toast.error(err)
  }
  return (
    <button type="button" onClick={save} title={`${f.file_name} · ${fileSize(f.size_bytes)}`}
      className={`inline-flex h-7 max-w-full items-center gap-1.5 rounded-full border bg-background px-2.5 text-xs hover:text-primary ${FOCUS_RING}`}>
      <Paperclip aria-hidden className="size-3.5 shrink-0" /><span className="truncate">{f.file_name}</span>
      <span className="shrink-0 text-muted-foreground">{fileSize(f.size_bytes)}</span>
    </button>
  )
}

/** The files of one comment, under its text (CR-026 mục H): pictures as a grid of small images, the other files as chips. */
export default function CommentFiles({ files }: { files: CommentFileOut[] }) {
  if (files.length === 0) return null
  const pictures = files.filter((f) => f.is_image)
  const others = files.filter((f) => !f.is_image)
  return (
    <div className="mt-2.5 space-y-2">
      {pictures.length > 0 && <div className="flex flex-wrap gap-2">{pictures.map((f) => <ImageThumb key={f.id} f={f} />)}</div>}
      {others.length > 0 && <div className="flex flex-wrap gap-2">{others.map((f) => <FileChip key={f.id} f={f} />)}</div>}
    </div>
  )
}
