// Formatting of normalization numbers (menu 4). The backend sends Decimal strings; these helpers only change how they
// look ("−15%", "23%", "6.5943"), never the value. The 7 levels and the 10 ratings come from the backend too.

/** "-0.1500" → "−15%", "0" → "0%", "0.0500" → "+5%"; null → null. */
export function pctText(v: string | null | undefined, sign = true): string | null {
  if (v === null || v === undefined) return null
  const n = Math.round(Number(v) * 1000) / 10
  const s = Number.isInteger(n) ? String(Math.abs(n)) : Math.abs(n).toFixed(1)
  if (n === 0) return '0%'
  return `${n < 0 ? '−' : sign ? '+' : ''}${s}%`
}

/** Share 0.166667 → "16,7%" (one decimal, Vietnamese comma as in decision 0035: "47,4%", "12%"). */
export const shareText = (v: string | null | undefined) =>
  (v === null || v === undefined ? null : `${(Number(v) * 100).toFixed(1).replace(/\.0$/, '').replace('.', ',')}%`)

/** Deviation in percentage points 0.354 → "+35,4%", −0.05 → "−5%" (corner of a level card, CR-033 B9). */
export function devText(v: string): string {
  const n = Math.round(Number(v) * 1000) / 10
  return `${n > 0 ? '+' : n < 0 ? '−' : ''}${Math.abs(n).toFixed(1).replace(/\.0$/, '').replace('.', ',')}%`
}

/** The three lines of the bell curve, the level cards and the warning bar, one name each (decision 0035 B6). */
export const LINE = { ideal: 'Ideal (Standard)', actual: 'Actual (Pre Norm)', final: 'Final (Post Norm)' } as const

/** Score with 4 digits on screen (ADR-09); the 6 digits go in the tooltip. */
export const score4 = (v: string | null | undefined) => (v === null || v === undefined ? null : Number(v).toFixed(4))

/** Level code → its percent: NL-M15 → -0.15. */
export function levelPct(code: string): number {
  if (code === 'NL-000') return 0
  const n = Number(code.slice(4)) / 100
  return code[3] === 'M' ? -n : n
}

/** "NL-M05" → "NL-M05 (−5%)", "NL-000" → "NL-000 (0%)", "NL-P05" → "NL-P05 (+5%)". */
export function levelLabel(code: string): string {
  return /^NL-(000|[MP]\d{2})$/.test(code) ? `${code} (${pctText(String(levelPct(code)))})` : code
}

/** One step up / down in the 7 levels −15% … +15% (docx Bảng 41: nút ↑ ↓ chuyển qua 7 mức). */
export function stepLevel(current: string | null | undefined, dir: 1 | -1, codes: string[]): string | null {
  const i = codes.indexOf(current ?? 'NL-000')
  const j = (i < 0 ? codes.indexOf('NL-000') : i) + dir
  return j >= 0 && j < codes.length ? codes[j] : null
}

/** Code of the level whose percent is `pct` ("-0.1500" → NL-M15). */
export function codeOfPct(pct: string | null | undefined): string | null {
  if (pct === null || pct === undefined) return null
  const n = Math.round(Number(pct) * 100)
  return n === 0 ? 'NL-000' : `NL-${n > 0 ? 'P' : 'M'}${String(Math.abs(n)).padStart(2, '0')}`
}

export const LEVEL_CODES = ['NL-M15', 'NL-M10', 'NL-M05', 'NL-000', 'NL-P05', 'NL-P10', 'NL-P15']
