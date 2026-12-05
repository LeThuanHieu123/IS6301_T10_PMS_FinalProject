import { Trash2 } from 'lucide-react'
import { type Touched, type Weights, kpiKey, kraKey, sum } from '@/lib/addKpi'
import RichText from '@/components/ds/RichText'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

type Props = {
  groups: Touched[]
  weights: Weights
  errors: Record<string, string>
  onWeight: (key: string, value: string) => void
  onUnpick: (kpiCode: string) => void
}

type Line = { code: string; name: string; description?: string | null; target: number | null; unit?: string | null; fresh: boolean }

/** Step 2 of "Thêm KRA & KPI" (CR-015 mục 7, like the sample "Weightage & Target Adjustment"): one block per KRA the
 *  picked KPI go into. The KRA weight (blank for a KRA new to the template) and every KPI of that KRA in the template
 *  (kept ones with their weight, new ones blank, with a bin to drop them). Target belongs to the KPI (same in every
 *  template): read only. Reasons of a refused save show under their input (kra.<code>.kra_weight, kpi.<code>.weight_in_kra). */
export default function AddKpiWeights({ groups, weights, errors, onWeight, onUnpick }: Props) {
  const input = (key: string, field: string, label: string) => {
    const err = errors[`${key}.${field}`]
    const id = `ak-${key.replace('.', '-')}`
    return (
      <div>
        <div className="relative">
          <Input id={id} inputMode="decimal" aria-label={label} value={weights[key] ?? ''} aria-invalid={!!err} aria-describedby={err ? `${id}-msg` : undefined}
            onChange={(e) => onWeight(key, e.target.value)} className="pr-8 text-right tabular-nums" />
          <span aria-hidden className="pointer-events-none absolute top-1/2 right-3 -translate-y-1/2 text-sm text-muted-foreground">%</span>
        </div>
        {err && <p id={`${id}-msg`} className="mt-1 text-xs whitespace-normal text-destructive">{err}</p>}
      </div>
    )
  }
  return (
    <div className="space-y-5">
      <p className="text-sm text-muted-foreground">Nhập trọng số KRA và trọng số KPI trong KRA (lớn hơn 0 tới 100%). Template Draft lưu được khi tổng chưa đủ 100%; Publish thì phải đủ (BR-02).
        Target là thuộc tính của KPI, mọi template dùng chung: sửa ở 2.1.</p>
      {groups.map((g) => {
        const lines: Line[] = [
          ...g.kept.map((k) => ({ code: k.kpi_code, name: k.kpi_name, description: k.description, target: k.target, unit: k.unit, fresh: false })),
          ...g.picked.map((k) => ({ code: k.kpi_code, name: k.kpi_name, description: k.description, target: k.target, unit: k.unit, fresh: true })),
        ]
        const total = sum(lines.map((l) => weights[kpiKey(l.code)] ?? ''))
        const kraW = Number(weights[kraKey(g.kra_code)]) || 0
        const bad = kraW > 0 && total !== 100
        return (
          <section key={g.kra_code} aria-label={g.kra_name} className="space-y-3 rounded-xl border bg-muted/60 p-4">
            <div className="grid items-start gap-3 sm:grid-cols-[minmax(0,1fr)_11rem]">
              <div>
                <h3 className="text-base font-semibold">{g.kra_name}</h3>
                <p className="mt-0.5 text-sm text-muted-foreground"><span className="font-mono">{g.kra_code}</span> · {g.isNew ? 'KRA mới với template' : 'Đã có trong template'}</p>
              </div>
              <div className="space-y-1.5">
                <label htmlFor={`ak-kra-${g.kra_code}`} className="flex gap-1 text-sm text-muted-foreground">Trọng số KRA<span aria-hidden className="text-destructive">*</span></label>
                {input(kraKey(g.kra_code), 'kra_weight', `Trọng số KRA ${g.kra_code} (%)`)}
              </div>
            </div>
            <div className="overflow-hidden rounded-lg border bg-card">
              <Table bare className="table-fixed">
                <colgroup><col style={{ width: '3rem' }} /><col style={{ width: '14rem' }} /><col /><col style={{ width: '8rem' }} /><col style={{ width: '9.5rem' }} /><col style={{ width: '3.5rem' }} /></colgroup>
                <TableHeader>
                  <TableRow><TableHead className="text-center">#</TableHead><TableHead>KPI</TableHead><TableHead>Mô tả</TableHead><TableHead>Target</TableHead>
                    <TableHead>Trọng số trong KRA <span aria-hidden className="text-destructive">*</span></TableHead><TableHead><span className="sr-only">Bỏ</span></TableHead></TableRow>
                </TableHeader>
                <TableBody>
                  {lines.map((l, i) => (
                    <TableRow key={l.code} className="align-top">
                      <TableCell className="pt-4 text-center text-muted-foreground tabular-nums">{i + 1}</TableCell>
                      <TableCell className="pt-3 whitespace-normal"><div className="font-medium">{l.name}</div><div className="font-mono text-xs text-muted-foreground">{l.code}{l.fresh ? ' · mới' : ''}</div></TableCell>
                      <TableCell className="pt-3 whitespace-normal"><RichText value={l.description} lines={2} className="text-sm text-muted-foreground" /></TableCell>
                      <TableCell className="pt-3 whitespace-normal tabular-nums">{l.target ?? '—'}{l.unit && <div className="text-xs text-muted-foreground">{l.unit}</div>}</TableCell>
                      <TableCell className="whitespace-normal">{input(kpiKey(l.code), 'weight_in_kra', `Trọng số ${l.code} trong ${g.kra_code} (%)`)}</TableCell>
                      <TableCell className="text-center">
                        {l.fresh && <Button variant="ghost" size="icon-lg" aria-label={`Bỏ ${l.code}`} title={`Bỏ ${l.code}`} onClick={() => onUnpick(l.code)} className="text-destructive hover:text-destructive"><Trash2 className="size-4" /></Button>}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
            <p className={`text-sm ${bad ? 'font-semibold text-destructive' : 'text-muted-foreground'}`}>Tổng trọng số KPI trong KRA: {total}%{bad ? ' (cần 100%)' : ''}</p>
          </section>
        )
      })}
    </div>
  )
}
