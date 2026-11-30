// What the page checks of a file before a comment is sent (BR-16.7, the file rules of BR-46.3). The backend checks again and
// stays the judge; these are its words, so the reason on the page is the one the backend would give.
export const MAX_FILES = 5
export const MAX_BYTES = 5 * 1024 * 1024
export const FILE_TYPES = ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'jpg', 'jpeg', 'png']
export const IMAGE_TYPES = ['jpg', 'jpeg', 'png']
export const ACCEPT_FILES = FILE_TYPES.map((t) => `.${t}`).join(',')
export const ACCEPT_IMAGES = IMAGE_TYPES.map((t) => `.${t}`).join(',')

const ext = (name: string) => (name.includes('.') ? name.split('.').pop()!.toLowerCase() : '')
export const isImageFile = (f: File) => IMAGE_TYPES.includes(ext(f.name))
export const fileSize = (n: number) => (n >= 1024 * 1024 ? `${(n / 1024 / 1024).toFixed(1)} MB` : `${Math.max(1, Math.round(n / 1024))} KB`)

/** Adds `picked` to the files already chosen: the ones that pass are kept (at most 5 in all), each one that does not is named
 *  with its reason. `images` = the button "Ảnh", which takes only JPG / PNG. */
export function addFiles(chosen: File[], picked: File[], images = false): { files: File[]; problems: string[] } {
  const files = [...chosen]
  const problems: string[] = []
  for (const f of picked) {
    const type = ext(f.name)
    if (files.length >= MAX_FILES) problems.push(`${f.name}: mỗi comment tối đa ${MAX_FILES} file`)
    else if (!FILE_TYPES.includes(type) || (images && !IMAGE_TYPES.includes(type))) problems.push(`${f.name}: chỉ nhận ${images ? 'ảnh JPG / PNG' : 'PDF, Word, Excel, PowerPoint, ảnh JPG / PNG'}`)
    else if (f.size === 0) problems.push(`${f.name}: file rỗng`)
    else if (f.size > MAX_BYTES) problems.push(`${f.name}: file quá 5 MB`)
    else files.push(f)
  }
  return { files, problems }
}
