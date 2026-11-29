// The template being edited on screen (create / edit drawer of 2.2) and its conversion to the save form. Weights stay as
// typed text until saved; an empty weight is sent as null so the backend says "bắt buộc nhập" under it (BR-02.1).
import type { KpiIn } from '@/data/library'
import type { Template, TemplateIn } from '@/data/templates'

export type KpiDraft = {
  key: string
  kpi_code: string | null          // null = KPI created inside the template (BR-03.3), code made on save
  new_kpi: KpiIn | null
  weight: string
  name: string
  progress_type: string
  target: number | null
  unit: string | null
  auto_rating: string
  status: string
}
export type KraDraft = { kra_code: string; kra_name: string; weight: string; kpis: KpiDraft[] }
export type TemplateDraft = { template_name: string; designation_codes: string[]; applicable_campus_codes: string[]; description: string; kras: KraDraft[] }

let seq = 0
export const newKey = () => `k${++seq}`

const w = (v: number | null | undefined) => (v === null || v === undefined ? '' : String(v))
const n = (s: string) => (s.trim() === '' ? null : Number(s))

export function fromTemplate(t: Template): TemplateDraft {
  return {
    template_name: t.template_name, designation_codes: t.designation_codes, applicable_campus_codes: t.applicable_campus_codes,
    description: t.description ?? '',
    kras: t.kras.map((k) => ({
      kra_code: k.kra_code, kra_name: k.kra_name, weight: w(k.kra_weight),
      kpis: k.kpis.map((p) => ({ key: newKey(), kpi_code: p.kpi_code, new_kpi: null, weight: w(p.weight_in_kra), name: p.kpi_name,
        progress_type: p.progress_type, target: p.target ?? null, unit: p.unit ?? null, auto_rating: p.auto_rating, status: p.kpi_status })),
    })),
  }
}

export function toForm(d: TemplateDraft, revision?: number): TemplateIn {
  return {
    template_name: d.template_name, designation_codes: d.designation_codes, applicable_campus_codes: d.applicable_campus_codes,
    description: d.description, revision: revision ?? null,
    kras: d.kras.map((k) => ({
      kra_code: k.kra_code, kra_weight: n(k.weight),
      kpis: k.kpis.map((p) => (p.new_kpi ? { new_kpi: p.new_kpi, weight_in_kra: n(p.weight) } : { kpi_code: p.kpi_code, weight_in_kra: n(p.weight) })),
    })),
  }
}

/** Key of the error of a KPI row under the backend's `fields`: kpi.<code>.<field>, or new.<kra>.<index>.<field>. */
export function rowKey(kra: string, index: number, p: KpiDraft): string {
  return p.kpi_code ? `kpi.${p.kpi_code}` : `new.${kra}.${index}`
}
