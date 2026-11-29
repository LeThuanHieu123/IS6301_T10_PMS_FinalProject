/** ISO date (yyyy-mm-dd) to the Vietnamese display format dd/mm/yyyy. */
export function fmt(iso: string): string {
  const [y, m, d] = iso.split('-')
  return d && m && y ? `${d}/${m}/${y}` : iso
}

/** Initials for an avatar circle: family name + given name (e.g. Cao Minh Quân → CQ). */
export function initials(name: string | null | undefined): string {
  const w = (name ?? '').trim().split(/\s+/).filter(Boolean)
  if (!w.length) return '?'
  return ((w.length > 1 ? w[0][0] : '') + w[w.length - 1][0]).toUpperCase()
}

/** Text for searching without Vietnamese accents: lower case, accents removed, đ → d ("Tạ Bảo Ngọc" → "ta bao ngoc"). */
export function fold(text: string): string {
  return text.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'D').toLowerCase()
}
