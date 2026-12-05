import { Plus, Trash2 } from 'lucide-react'
import type { KpiRow } from '@/data/library'
import { CODE_PLACEHOLDER } from '@/lib/field'
import { type KpiDraft, type KraDraft, newKey, rowKey } from '@/lib/templateDraft'
import { effective, pct, sum } from '@/lib/weights'
import Combobox, { type ComboOpt } from '@/components/ds/Combobox'
import FormField from '@/components/ds/FormField'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

type Props = {
  kra: KraDraft
  errors: Record<string, string>
  library: KpiRow[]                     // every KPI of the library (Corporate HR sees all)
  kraOptions: ComboOpt[]                // KRA that may still be added (Active, not in the template)
  onPick: (code: string) => void        // another KRA for this row (only while it has no KPI)
  onChange: (k: KraDraft) => void
  onRemove: () => void
  onNewKpi?: () => void                 // absent in the proposal of a campus: only KPI of the library (BR-10.1)
}

const REMOVE = 'border-destructive/40 text-destructive hover:bg-destructive/10 hover:text-destructive'

/** One KRA of the template being edited, as one row of the KRA - KPI box (sample UI, CR-014 mục 3): KRA | Trọng số KRA
 *  (%) | remove, the same grid for every KRA; under it the KPI lines in one table (same columns for every KRA) with
 *  their weight in the KRA and the effective weight worked out live (BR-03.2); "+ Thêm KPI" (KPI the backend marks
 *  addable: Active, BR-01.1), "Tạo KPI mới" and the KPI total, red when it is not 100% (DR-03; every KRA is checked,
 *  BR-02.4 of docs v26). Every weight is required and more than 0 up to 100% (BR-02.1, DR-10: the backend refuses 0%). */
export default function KraBlock({ kra, errors, library, kraOptions, onPick, onChange, onRemove, onNewKpi }: Props) {
  const total = sum(kra.kpis.map((p) => p.weight))
  const short = total !== 100
  const inTemplate = new Set(kra.kpis.map((p) => p.kpi_code))
  const options = library.filter((k) => k.kra_code === kra.kra_code && k.addable && !inTemplate.has(k.kpi_code))
    .map((k) => ({ value: k.kpi_code, label: `${k.kpi_code} · ${k.kpi_name}`, sub: `${k.progress_type} · target ${k.target} ${k.unit ?? ''}` }))
  const setKpi = (i: number, patch: Partial<KpiDraft>) => onChange({ ...kra, kpis: kra.kpis.map((p, j) => (j === i ? { ...p, ...patch } : p)) })
  const add = (code: string) => {
    const k = library.find((x) => x.kpi_code === code)
    if (!k) return
    onChange({ ...kra, kpis: [...kra.kpis, { key: newKey(), kpi_code: k.kpi_code, new_kpi: null, weight: '', name: k.kpi_name, progress_type: k.progress_type,
      target: k.target, unit: k.unit ?? null, auto_rating: k.achievement_input === 'Automation' ? 'Y' : 'N', status: k.status }] })
  }
  const kraErr = errors[`kra.${kra.kra_code}.kra_weight`]
  const pickErr = errors[`kra.${kra.kra_code}.kra_code`]
  const rowErrors = (i: number, p: KpiDraft) => Object.entries(errors)
    .filter(([key]) => key.startsWith(`${rowKey(kra.kra_code, i, p)}.`) && !key.endsWith('.weight_in_kra')).map(([, m]) => m)
  const pickId = `te-pick-${kra.kra_code}`
  return (
    <section className="space-y-4 rounded-lg border bg-card p-4" aria-label={`KRA ${kra.kra_code}`}>
      <div className="grid grid-cols-[minmax(0,1fr)_11rem_2.5rem] items-start gap-3">
        <FormField id={pickId} label="KRA" required error={pickErr}>
          <Select value={kra.kra_code} disabled={kra.kpis.length > 0} onValueChange={onPick}>
            <SelectTrigger id={pickId} className="w-full" aria-invalid={!!pickErr} aria-describedby={pickErr ? `${pickId}-msg` : undefined}
              title={kra.kpis.length ? 'Bỏ hết KPI của KRA này thì đổi được KRA' : undefined}>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value={kra.kra_code}>{kra.kra_code} · {kra.kra_name}</SelectItem>
              {kraOptions.map((o) => <SelectItem key={o.value} value={o.value}>{o.label}</SelectItem>)}
            </SelectContent>
          </Select>
        </FormField>
        <FormField id={`te-kra-${kra.kra_code}`} label="Trọng số KRA (%)" required error={kraErr}>
          <Input id={`te-kra-${kra.kra_code}`} type="number" step="any" min="0.01" max="100" value={kra.weight} aria-invalid={!!kraErr}
            aria-describedby={kraErr ? `te-kra-${kra.kra_code}-msg` : undefined} onChange={(e) => onChange({ ...kra, weight: e.target.value })} />
        </FormField>
        <Button variant="outline" size="icon-lg" className={`mt-5 ${REMOVE}`} aria-label={`Bỏ ${kra.kra_code}`} title="Bỏ KRA" onClick={onRemove}>
          <Trash2 className="size-4" />
        </Button>
      </div>
      {kra.kpis.length > 0 && (
        <Table bare className="table-fixed">
          <colgroup><col /><col className="w-28" /><col className="w-32" /><col className="w-36" /><col className="w-28" /><col className="w-14" /></colgroup>
          <TableHeader>
            <TableRow>
              <TableHead>KPI</TableHead><TableHead>Cách đo</TableHead><TableHead>Target</TableHead>
              <TableHead className="whitespace-normal">Trọng số trong KRA (%) <span aria-hidden className="text-destructive">*</span></TableHead>
              <TableHead className="whitespace-normal">Hiệu lực (%)</TableHead><TableHead><span className="sr-only">Bỏ KPI</span></TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {kra.kpis.map((p, i) => {
              const wkey = `${rowKey(kra.kra_code, i, p)}.weight_in_kra`
              const other = rowErrors(i, p)
              return (
                <TableRow key={p.key} className="align-top">
                  <TableCell className="whitespace-normal">
                    <div className="truncate" title={p.name}>{p.name}</div>
                    <div className="mt-1 flex items-center gap-2">
                      <span className="font-mono text-xs text-muted-foreground">{p.kpi_code ?? CODE_PLACEHOLDER}</span>
                      <StatusBadge entity="KPI" status={p.status} />
                    </div>
                    {other.length > 0 && <p className="mt-1 text-xs text-destructive">{other.join('; ')}</p>}
                  </TableCell>
                  <TableCell>{p.progress_type}</TableCell>
                  <TableCell className="truncate tabular-nums" title={`${p.target ?? ''} ${p.unit ?? ''}`}>
                    {p.target}{p.unit && <span className="text-muted-foreground"> {p.unit}</span>}
                  </TableCell>
                  <TableCell>
                    <Input type="number" step="any" min="0.01" max="100" aria-label={`Trọng số ${p.kpi_code ?? p.name} trong ${kra.kra_code}`} value={p.weight}
                      aria-invalid={!!errors[wkey]} onChange={(e) => setKpi(i, { weight: e.target.value })} />
                    {errors[wkey] && <p className="mt-1 text-xs whitespace-normal text-destructive">{errors[wkey]}</p>}
                  </TableCell>
                  <TableCell>
                    <Input disabled aria-label={`Trọng số hiệu lực ${p.kpi_code ?? p.name}`} value={effective(kra.weight, p.weight) ?? ''} placeholder="Tự tính" />
                  </TableCell>
                  <TableCell>
                    <Button variant="ghost" size="icon" className="text-destructive" aria-label={`Bỏ ${p.kpi_code ?? p.name}`} title="Bỏ KPI"
                      onClick={() => onChange({ ...kra, kpis: kra.kpis.filter((_, j) => j !== i) })}><Trash2 className="size-4" /></Button>
                  </TableCell>
                </TableRow>
              )
            })}
          </TableBody>
        </Table>
      )}
      <div className="flex flex-wrap items-center gap-2">
        <Combobox id={`te-add-${kra.kra_code}`} options={options} value="" onChange={add} searchLabel="Tìm mã, tên KPI"
          empty="Không còn KPI Active nào của KRA này" button={<><Plus className="size-4" />Thêm KPI</>} />
        {onNewKpi && <Button variant="outline" onClick={onNewKpi}><Plus className="size-4" />Tạo KPI mới</Button>}
        <span aria-live="polite" className={`ml-auto text-sm ${short ? 'text-destructive' : 'text-muted-foreground'}`}>
          {`Tổng KPI trong KRA: ${pct(total)}${short ? ' (cần 100%)' : ''}`}
        </span>
      </div>
    </section>
  )
}
