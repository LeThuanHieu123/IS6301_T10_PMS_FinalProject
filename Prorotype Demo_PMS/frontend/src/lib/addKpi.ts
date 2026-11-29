// Popup "Thêm KRA & KPI" of a template (CR-015 mục 7): which KRA the picked KPI touch, and the template draft to save
// once the weights are typed. The save is the same as the Sửa form (toForm); the backend checks everything (BR-02, BR-01.1).
import type { KpiRow, KraRow } from '@/data/library'
import type { Template } from '@/data/templates'
import { type TemplateDraft, fromTemplate, newKey } from '@/lib/templateDraft'

/** One KRA of step 2: in the template already (its weight and KPI shown, editable) or new; the KPI picked under it. */
export type Touched = { kra_code: string; kra_name: string; isNew: boolean; weight: number | null; kept: Template['kras'][number]['kpis']; picked: KpiRow[] }

/** Weight inputs of step 2, keyed kra.<code> / kpi.<code> like the backend's field errors (…kra_weight / …weight_in_kra). */
export type Weights = Record<string, string>

export const kraKey = (code: string) => `kra.${code}`
export const kpiKey = (code: string) => `kpi.${code}`

export function touched(t: Template, picked: string[], kpis: KpiRow[], kras: KraRow[]): Touched[] {
  const have = new Set(t.kras.flatMap((k) => k.kpis.map((p) => p.kpi_code)))     // saved already: not picked any more
  const rows = picked.filter((c) => !have.has(c)).map((c) => kpis.find((k) => k.kpi_code === c)).filter(Boolean) as KpiRow[]
  const codes = [...new Set(rows.map((k) => k.kra_code))]
  const inTpl = t.kras.filter((k) => codes.includes(k.kra_code))
  const fresh = kras.filter((k) => codes.includes(k.kra_code) && !t.kras.some((x) => x.kra_code === k.kra_code))
  return [
    ...inTpl.map((k) => ({ kra_code: k.kra_code, kra_name: k.kra_name, isNew: false, weight: k.kra_weight, kept: k.kpis, picked: rows.filter((p) => p.kra_code === k.kra_code) })),
    ...fresh.map((k) => ({ kra_code: k.kra_code, kra_name: k.kra_name, isNew: true, weight: null, kept: [], picked: rows.filter((p) => p.kra_code === k.kra_code) })),
  ]
}

/** First values of step 2: what the template has, blank for what is new (the backend says "bắt buộc nhập", BR-02.1). */
export function firstWeights(groups: Touched[], old: Weights): Weights {
  const w: Weights = {}
  for (const g of groups) {
    w[kraKey(g.kra_code)] = old[kraKey(g.kra_code)] ?? (g.weight === null ? '' : String(g.weight))
    for (const k of g.kept) w[kpiKey(k.kpi_code)] = old[kpiKey(k.kpi_code)] ?? String(k.weight_in_kra)
    for (const k of g.picked) w[kpiKey(k.kpi_code)] = old[kpiKey(k.kpi_code)] ?? ''
  }
  return w
}

/** The template with the picked KPI added under their KRA and the typed weights (Sửa form shape). */
export function merged(t: Template, groups: Touched[], w: Weights): TemplateDraft {
  const d = fromTemplate(t)
  for (const g of groups) {
    let kra = d.kras.find((k) => k.kra_code === g.kra_code)
    if (!kra) {
      kra = { kra_code: g.kra_code, kra_name: g.kra_name, weight: '', kpis: [] }
      d.kras.push(kra)
    }
    kra.weight = w[kraKey(g.kra_code)] ?? kra.weight
    for (const p of kra.kpis) if (p.kpi_code && w[kpiKey(p.kpi_code)] !== undefined) p.weight = w[kpiKey(p.kpi_code)]
    for (const k of g.picked) {
      kra.kpis.push({ key: newKey(), kpi_code: k.kpi_code, new_kpi: null, weight: w[kpiKey(k.kpi_code)] ?? '', name: k.kpi_name,
        progress_type: k.progress_type, target: k.target, unit: k.unit ?? null, auto_rating: k.achievement_input === 'Automation' ? 'Y' : 'N', status: k.status })
    }
  }
  return d
}

/** Sum of typed weights (blank = 0), only to show the totals while typing; the backend decides. */
export const sum = (xs: string[]) => Math.round(xs.reduce((n, x) => n + (Number(x) || 0), 0) * 10000) / 10000
