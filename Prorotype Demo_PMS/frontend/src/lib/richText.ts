// Mô tả / Ghi chú có định dạng (CR-015 mục 4). The backend keeps only <p>, <br>, <strong>, <em>, <u>, <ul>, <ol>, <li>
// (app.core.rich_text) and counts the letters a reader sees; these helpers count and read the same way on screen.

/** The letters a reader sees, spaces squeezed: for counters, search and two-line cells. "<p><b>Đạt</b> 80%</p>" → "Đạt 80%". */
export function plainText(html: string | null | undefined): string {
  if (!html) return ''
  if (!html.includes('<')) return html.replace(/\s+/g, ' ').trim()
  const doc = new DOMParser().parseFromString(html.replace(/<\/(p|li)>|<br\s*\/?>/gi, '$& '), 'text/html')
  return (doc.body.textContent ?? '').replace(/\s+/g, ' ').trim()
}

/** True when the value has no letter (an editor left with an empty paragraph is empty too). */
export const isBlank = (html: string | null | undefined) => plainText(html) === ''
