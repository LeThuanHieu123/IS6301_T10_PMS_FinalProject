// Weights of a template in % (30 = 30%). Live sums while editing (DR-03 colours the totals that are not 100%); the
// backend checks them again on save and on Publish (BR-02.2, BR-02.4).

/** 18 → "18%", 33.5 → "33.5%", null → "—". */
export function pct(v: number | null | undefined): string {
  return v === null || v === undefined || Number.isNaN(v) ? '—' : `${Number(v.toFixed(4))}%`
}

/** Sum of numbers typed in weight inputs ('' counts 0), rounded to 2 decimals like Numeric(5,2). */
export function sum(values: (number | string | null | undefined)[]): number {
  const total = values.reduce<number>((s, v) => s + (v === '' || v === null || v === undefined ? 0 : Number(v)), 0)
  return Math.round(total * 100) / 100
}

/** Effective weight = KRA weight × KPI weight in the KRA ÷ 100 (BR-03.2); null while one of them is empty. */
export function effective(kra: number | string | null | undefined, kpi: number | string | null | undefined): number | null {
  if (kra === '' || kra === null || kra === undefined || kpi === '' || kpi === null || kpi === undefined) return null
  return Number(((Number(kra) * Number(kpi)) / 100).toFixed(4))
}
