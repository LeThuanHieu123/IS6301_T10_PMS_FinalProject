import { useEffect, useMemo, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { ArrowLeft } from 'lucide-react'
import { toast } from 'sonner'
import { type ApiError, errorText, fieldErrors } from '@/data/api'
import { useKpis, useKras } from '@/data/library'
import { type Template, saveTemplate } from '@/data/templates'
import { type Weights, firstWeights, kraKey, merged, sum, touched } from '@/lib/addKpi'
import { toForm } from '@/lib/templateDraft'
import AddKpiPick from '@/components/template/AddKpiPick'
import AddKpiWeights from '@/components/template/AddKpiWeights'
import { Button } from '@/components/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog'
import { Skeleton } from '@/components/ui/skeleton'

/** "Thêm KRA & KPI" of the tab KRA & KPI (CR-015 mục 7, decision 0015 B7): a big popup in the middle of the screen, not a
 *  drawer, like the sample UI. Step 1 picks KPI of the library under their KRA; step 2 takes the weights (← goes back
 *  and keeps what was picked); "Xác nhận thêm" saves the template like the Sửa form (same backend checks, revision DR-05). */
export default function AddKpiDialog({ t, open, onClose }: { t: Template; open: boolean; onClose: () => void }) {
  const kras = useKras()
  const kpis = useKpis()
  const qc = useQueryClient()
  const [step, setStep] = useState<'pick' | 'weights'>('pick')
  const [picked, setPicked] = useState<string[]>([])
  const [weights, setWeights] = useState<Weights>({})
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [busy, setBusy] = useState(false)
  useEffect(() => { setStep('pick'); setPicked([]); setWeights({}); setErrors({}) }, [open])
  const inTemplate = useMemo(() => new Set(t.kras.flatMap((k) => k.kpis.map((p) => p.kpi_code))), [t.kras])
  const groups = useMemo(() => touched(t, picked, kpis.data?.rows ?? [], kras.data?.rows ?? []), [t, picked, kpis.data, kras.data])
  const toggle = (code: string) => setPicked((old) => (old.includes(code) ? old.filter((c) => c !== code) : [...old, code]))
  const next = () => { setWeights((old) => firstWeights(groups, old)); setStep('weights') }
  const unpick = (code: string) => {
    const left = picked.filter((c) => c !== code)
    setPicked(left)
    if (!left.length) setStep('pick')
  }
  // KRA total after adding: every KRA of the template, with the weights typed here for the KRA shown in step 2
  const kraTotal = sum([...t.kras.map((k) => weights[kraKey(k.kra_code)] ?? String(k.kra_weight)),
    ...groups.filter((g) => g.isNew).map((g) => weights[kraKey(g.kra_code)] ?? '')])
  const confirm = async () => {
    setBusy(true)
    const r = await saveTemplate(t.template_code, toForm(merged(t, groups, weights), t.revision))
    setBusy(false)
    if (r.error) {
      setErrors(fieldErrors(r.error))
      const stale = (r.error as ApiError).code === 'DR-05'
      toast.error(errorText(r.error), stale ? { action: { label: 'Tải lại', onClick: () => window.location.reload() }, duration: 10000 } : undefined)
      return
    }
    toast.success(`Đã thêm ${picked.length} KPI vào ${t.template_code}`)
    ;['template', 'templates', 'template-history', 'kpis', 'kpi'].forEach((k) => qc.invalidateQueries({ queryKey: [k] }))
    onClose()
  }
  const loading = kras.isLoading || kpis.isLoading
  return (
    <Dialog open={open} onOpenChange={(o) => !o && onClose()}>
      <DialogContent className="flex max-h-[92vh] flex-col gap-0 p-0 sm:max-w-6xl">
        <DialogHeader className="border-b px-6 pt-5 pb-4">
          <div className="flex items-center gap-2">
            {step === 'weights' && (
              <Button variant="ghost" size="icon-lg" aria-label="Quay lại bước chọn KPI" title="Quay lại bước chọn KPI" onClick={() => setStep('pick')} className="-ml-2">
                <ArrowLeft className="size-5" />
              </Button>
            )}
            <DialogTitle className="text-xl">{step === 'pick' ? 'Thêm KPI từ library' : 'Trọng số của KRA, KPI'}</DialogTitle>
          </div>
          <DialogDescription>{t.template_code} · {t.template_name} · bước {step === 'pick' ? '1' : '2'} / 2</DialogDescription>
        </DialogHeader>
        <div className="min-h-0 flex-1 overflow-y-auto px-6 py-5">
          {loading && <Skeleton className="h-64 w-full" />}
          {!loading && step === 'pick' && <AddKpiPick kras={kras.data?.rows ?? []} kpis={kpis.data?.rows ?? []} inTemplate={inTemplate} picked={picked} onToggle={toggle} />}
          {!loading && step === 'weights' && <AddKpiWeights groups={groups} weights={weights} errors={errors} onUnpick={unpick}
            onWeight={(k, v) => setWeights((old) => ({ ...old, [k]: v }))} />}
        </div>
        <div className="flex flex-wrap items-center gap-3 border-t px-6 py-4">
          <div>
            <div className="text-sm text-muted-foreground">{step === 'pick' ? 'KPI đã chọn' : 'Tổng trọng số KRA sau khi thêm'}</div>
            <div className={`text-xl font-semibold tabular-nums ${step === 'weights' && kraTotal !== 100 ? 'text-destructive' : ''}`}>
              <span>{step === 'pick' ? picked.length : `${kraTotal}%`}</span>{step === 'weights' && <span className="ml-2 text-sm font-normal text-muted-foreground">· thêm {picked.length} KPI</span>}
            </div>
          </div>
          <div className="ml-auto flex gap-2">
            {step === 'pick'
              ? <><Button variant="outline" onClick={onClose}>Hủy</Button><Button disabled={!picked.length} onClick={next}>Tiếp: nhập trọng số</Button></>
              : <><Button variant="outline" onClick={() => setStep('pick')}>Quay lại</Button><Button disabled={busy} onClick={confirm}>Xác nhận thêm</Button></>}
          </div>
        </div>
      </DialogContent>
    </Dialog>
  )
}
