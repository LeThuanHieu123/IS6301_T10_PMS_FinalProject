import { useEffect, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText, fieldErrors } from '@/data/api'
import { saveNormSettings, useNormSettings } from '@/data/normalization'
import { fmtAt } from '@/lib/stamps'
import { pctText } from '@/lib/norm'
import FormDrawer, { FormActions } from '@/components/ds/FormDrawer'
import FormField from '@/components/ds/FormField'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

type Row = { level_code: string; points: number; share: string; tol: string }
const pct = (v: string) => String(Math.round(Number(v) * 10000) / 100)

/** Settings of menu 4 (PM-36; BR-27.1, BR-25.2, BR-23.1): the guideline distribution typed as percents (stored as fractions),
 *  its total (must be 100%) and the ideal mean it gives, the minimum people of a campus, the 7 levels (shown only). Opened by
 *  "Sửa" of the tab Cài đặt chuẩn hóa (CR-033 B7). */
export default function SettingsDrawer({ open, onClose }: { open: boolean; onClose: () => void }) {
  const qc = useQueryClient()
  const s = useNormSettings(open)
  const [rows, setRows] = useState<Row[]>([])
  const [min, setMin] = useState('5')
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  useEffect(() => {
    if (open && s.data) {
      setRows(s.data.guideline.map((g) => ({ level_code: g.level_code, points: g.points, share: pct(g.standard_share), tol: pct(g.tolerance) })))
      setMin(String(s.data.min_pool_size))
      setErrors({})
    }
  }, [open, s.data])
  const total = rows.reduce((a, r) => a + (Number(r.share) || 0), 0)
  const ideal = rows.reduce((a, r) => a + ((Number(r.share) || 0) / 100) * r.points, 0)
  const edit = (i: number, k: 'share' | 'tol', v: string) => setRows(rows.map((r, j) => (j === i ? { ...r, [k]: v } : r)))
  const save = async () => {
    setBusy(true)
    const body = rows.map((r) => ({ level_code: r.level_code, standard_share: Number(r.share) / 100, tolerance: Number(r.tol) / 100 }))
    const { error } = await saveNormSettings(body, min === '' ? null : Number(min))
    setBusy(false)
    if (error) { setErrors(fieldErrors(error)); toast.error(errorText(error)); return }
    await Promise.all(['norm-settings', 'board', 'pools'].map((k) => qc.invalidateQueries({ queryKey: [k] })))
    toast.success('Đã lưu cài đặt chuẩn hóa')
    onClose()
  }
  return (
    <FormDrawer open={open} onClose={onClose} title="Cài đặt chuẩn hóa"
      description="Guideline distribution chỉ để tham chiếu và cảnh báo, không chặn publish (BR-27.1).">
      {s.isLoading && <p className="text-sm text-muted-foreground">Đang tải…</p>}
      {s.data && (
        <div className="space-y-6">
          <section aria-label="Guideline distribution" className="rounded-xl border p-5">
            <h3 className="mb-3 text-sm font-semibold">Guideline distribution</h3>
            <div className="grid grid-cols-[4rem_4rem_1fr_1fr] items-center gap-x-4 gap-y-2 text-sm">
              <span className="text-muted-foreground">Mức</span><span className="text-muted-foreground">Điểm</span>
              <span className="text-muted-foreground">Tỷ lệ chuẩn (%) *</span><span className="text-muted-foreground">Dung sai (%) *</span>
              {rows.map((r, i) => [
                <span key={`${r.level_code}-l`} className="font-semibold">{r.level_code}</span>,
                <span key={`${r.level_code}-p`} className="tabular-nums">{r.points}</span>,
                <div key={`${r.level_code}-s`}>
                  <Input aria-label={`Tỷ lệ chuẩn ${r.level_code}`} inputMode="decimal" value={r.share} onChange={(e) => edit(i, 'share', e.target.value)}
                    aria-invalid={!!errors[`${r.level_code}.standard_share`]} />
                  {errors[`${r.level_code}.standard_share`] && <p className="mt-1 text-xs text-destructive">{errors[`${r.level_code}.standard_share`]}</p>}
                </div>,
                <div key={`${r.level_code}-t`}>
                  <Input aria-label={`Dung sai ${r.level_code}`} inputMode="decimal" value={r.tol} onChange={(e) => edit(i, 'tol', e.target.value)}
                    aria-invalid={!!errors[`${r.level_code}.tolerance`]} />
                  {errors[`${r.level_code}.tolerance`] && <p className="mt-1 text-xs text-destructive">{errors[`${r.level_code}.tolerance`]}</p>}
                </div>,
              ])}
            </div>
            <p className={`mt-3 text-sm ${errors.total ? 'text-destructive' : 'text-muted-foreground'}`}>
              Tổng {Math.round(total * 100) / 100}% (phải là 100%) · Điểm TB bell curve chuẩn {ideal.toFixed(2)}{errors.total ? ` · ${errors.total}` : ''}
            </p>
          </section>
          <FormField id="ns-min" label="Số người tối thiểu của campus" required error={errors.min_pool_size}
            note="Campus ít người hơn thì không có mức gợi ý tự động (BR-25.2).">
            <Input id="ns-min" inputMode="numeric" value={min} onChange={(e) => setMin(e.target.value.replace(/\D/g, ''))} className="max-w-32" />
          </FormField>
          <section aria-label="Danh mục mức chuẩn hóa" className="rounded-xl border p-5">
            <h3 className="mb-2 text-sm font-semibold">Danh mục mức chuẩn hóa (cố định, BR-23.1)</h3>
            <ul className="grid grid-cols-2 gap-1.5 text-sm sm:grid-cols-4">
              {s.data.levels.map((l) => <li key={l.level_code}><span className="font-mono text-xs">{l.level_code}</span> {l.name} ({pctText(l.pct)})</li>)}
            </ul>
          </section>
          <p className="text-xs text-muted-foreground">Cập nhật lần cuối: {s.data.updated_at ? `${fmtAt(s.data.updated_at)} · ${s.data.updated_by}` : '—'}</p>
        </div>
      )}
      <FormActions>
        <Button variant="outline" onClick={onClose}>Hủy</Button>
        <Button disabled={busy || !s.data} onClick={save}>Lưu cài đặt</Button>
      </FormActions>
    </FormDrawer>
  )
}
