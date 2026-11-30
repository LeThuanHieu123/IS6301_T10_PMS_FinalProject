// Files that go with a comment or a reply (BR-16.7, CR-026): fetching them with the token, saving them, and a picture as a
// blob URL for the small image inside the comment. The request carries the token, so a plain link or <img src> cannot be used.
import { useEffect, useState } from 'react'
import { getToken } from '@/data/api'
import type { components } from '@/data/schema'

export type CommentFileOut = components['schemas']['CommentFileOut']

async function fetchBlob(id: number): Promise<{ blob: Blob } | { error: string }> {
  const res = await fetch(`/api/comment-attachments/${id}`, { headers: { Authorization: `Bearer ${getToken() ?? ''}` } })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    return { error: body.message ?? 'Không tải được file' }
  }
  return { blob: await res.blob() }
}

/** The browser saves the file; null = done, else the reason. */
export async function downloadCommentFile(f: CommentFileOut): Promise<string | null> {
  const got = await fetchBlob(f.id)
  if ('error' in got) return got.error
  const url = URL.createObjectURL(got.blob)
  const a = document.createElement('a')
  a.href = url
  a.download = f.file_name
  a.click()
  URL.revokeObjectURL(url)
  return null
}

/** A blob URL for the picture of a comment (null while it loads or when it cannot be read); revoked when the picture leaves
 *  the page, so closing the drawer frees it. */
export function useBlobUrl(id: number): string | null {
  const [url, setUrl] = useState<string | null>(null)
  useEffect(() => {
    let made: string | null = null
    let live = true
    void fetchBlob(id).then((got) => {
      if (!live || 'error' in got) return
      made = URL.createObjectURL(got.blob)
      setUrl(made)
    })
    return () => { live = false; if (made) URL.revokeObjectURL(made) }
  }, [id])
  return url
}
