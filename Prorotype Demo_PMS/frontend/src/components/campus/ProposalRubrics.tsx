import { useState } from 'react'
import { PencilLine, Undo2 } from 'lucide-react'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { type CampusBlock, type LevelIn, resetCampusRubric } from '@/data/campus'
import type { KraDraft } from '@/lib/templateDraft'
import RubricEditDrawer from '@/components/template/RubricEditDrawer'
import { Button } from '@/components/ui/button'

type Row = { code: string; name: string; kra: string; progressType: string; unit: string | null }
type Props = {
  code: string                                      // template
  kras: KraDraft[]
  campus: CampusBlock
  rubrics: Record<string, LevelIn[]>
  onChange: (r: Record<string, LevelIn[]>) => void
  errors: Record<string, string>
}

const errorsOf = (errors: Record<string, string>, code: string) =>
  Object.fromEntries(Object.entries(errors).filter(([k]) => k.startsWith(`rubric.${code}.`)).map(([k, v]) => [k.slice(`rubric.${code}.`.length), v]))

/** The rubric part of a proposal (BR-06.2, BR-07.2, BR-08.2, DR-47): every KPI of the proposal, "Theo bản gốc" or "Đề xuất
 *  riêng"; "Sửa rubric" opens the rubric drawer on top, starting from the rubric riêng, else from what the backend gives
 *  (the bản gốc rubric, or the rubric chung of the version for a KPI the campus adds); Reset To Default asks the backend
 *  too. The levels stay in the proposal until it is sent; "Theo bản gốc" drops the rubric riêng. */
export default function ProposalRubrics({ code, kras, campus, rubrics, onChange, errors }: Props) {
  const [editing, setEditing] = useState<{ row: Row; levels: LevelIn[] } | null>(null)
  const rows: Row[] = kras.flatMap((k) => k.kpis.filter((p) => p.kpi_code)
    .map((p) => ({ code: p.kpi_code as string, name: p.name, kra: k.kra_code, progressType: p.progress_type, unit: p.unit })))
  const reset = async (kpi: string, part: 'range' | 'description' | 'both', levels: LevelIn[]) => {
    const r = await resetCampusRubric(code, campus.org_code, kpi, part, levels)
    if (r.error) toast.error(errorText(r.error))
    return (r.data as LevelIn[] | undefined) ?? null
  }
  const open = async (row: Row) => {
    const levels = rubrics[row.code] ?? (await reset(row.code, 'both', []))
    if (levels) setEditing({ row, levels })
  }
  return (
    <section aria-label="Rubric của bản đề xuất" className="space-y-3 rounded-xl border bg-muted/60 p-4">
      <h3 className="text-base font-semibold">Rubric</h3>
      {rows.map((r) => {
        const own = !!rubrics[r.code]
        const bad = Object.keys(errorsOf(errors, r.code)).length > 0 || !!errors[`rubric.${r.code}`]
        return (
          <div key={r.code} className="grid grid-cols-[minmax(0,1fr)_10rem_auto] items-center gap-3 rounded-lg border bg-card px-4 py-2.5">
            <div className="min-w-0">
              <div className="truncate font-medium" title={r.name}>{r.name}</div>
              <div className="font-mono text-xs text-muted-foreground">{r.code} · {r.kra}</div>
              {bad && <p className="text-xs text-destructive">Rubric sai quy tắc range: mở Sửa rubric để xem từng lỗi (BR-08.2)</p>}
            </div>
            <span className={`text-sm ${own ? 'font-medium text-primary' : 'text-muted-foreground'}`}>{own ? 'Đề xuất riêng' : 'Theo bản gốc'}</span>
            <div className="flex gap-2">
              {own && <Button variant="outline" size="sm" onClick={() => { const n = { ...rubrics }; delete n[r.code]; onChange(n) }}>
                <Undo2 className="size-4" />Theo bản gốc</Button>}
              <Button variant="outline" size="sm" onClick={() => open(r)}><PencilLine className="size-4" />Sửa rubric</Button>
            </div>
          </div>
        )
      })}
      <RubricEditDrawer saveLabel="Giữ trong bản đề xuất" onClose={() => setEditing(null)}
        onReset={editing ? (part, lv) => reset(editing.row.code, part, lv) : undefined}
        errors={editing ? errorsOf(errors, editing.row.code) : undefined}
        subject={editing && {
          title: `Rubric ${editing.row.code} · ${campus.org_code} đề xuất`, progressType: editing.row.progressType, unit: editing.row.unit,
          note: 'Rubric riêng chỉ có hiệu lực khi Corporate HR duyệt (BR-06.2, BR-10.3).', rubric: editing.levels,
        }}
        onSave={async (levels) => { if (editing) onChange({ ...rubrics, [editing.row.code]: levels }); return {} }} />
    </section>
  )
}
