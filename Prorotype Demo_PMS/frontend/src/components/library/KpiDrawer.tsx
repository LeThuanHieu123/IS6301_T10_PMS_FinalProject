import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { type KpiIn, createKpi, saveKpi, useKpi, useKras } from '@/data/library'
import FormDrawer from '@/components/ds/FormDrawer'
import KpiForm, { BLANK_KPI, kpiToForm } from '@/components/library/KpiForm'
import { Skeleton } from '@/components/ui/skeleton'

/** What the drawer opens: a new KPI (in a KRA when started from that KRA) or the KPI to edit. */
export type KpiDrawerOpen = { mode: 'new'; kra?: string } | { mode: 'edit'; code: string } | null

/** Tạo KPI / Sửa KPI of menu 2.1 (from the list cards and the KPI page). A new KPI is Draft, its code is made on save
 *  (BR-42.1, DR-44). Editing loads the KPI first: attributes locked by a Published template (BR-42.2) come disabled. */
export default function KpiDrawer({ open, onClose }: { open: KpiDrawerOpen; onClose: () => void }) {
  const qc = useQueryClient()
  const kras = useKras()
  const code = open?.mode === 'edit' ? open.code : undefined
  const kpi = useKpi(code)
  const k = code ? kpi.data : undefined
  // a new KPI goes into an Active KRA only (CR-014 diễn giải 2); editing shows the KRA it has (chosen once)
  const kraOpts = (kras.data?.rows ?? []).filter((x) => code || x.addable).map((x) => ({ value: x.kra_code, label: `${x.kra_code} ${x.kra_name}` }))
  const submit = async (v: KpiIn) => {
    const r = code ? await saveKpi(code, v) : await createKpi(v)
    if (r.error) toast.error(errorText(r.error))
    else {
      toast.success(code ? `Đã lưu ${code}` : `Đã tạo ${r.data?.kpi_code} (Draft)`)
      ;['kpis', 'kras', 'kpi', 'template', 'templates'].forEach((x) => qc.invalidateQueries({ queryKey: [x] }))
      onClose()
    }
    return r
  }
  return (
    <FormDrawer open={!!open} onClose={onClose} title={code ? `Sửa ${code}` : 'Tạo KPI'}
      description={code ? 'Sửa thuộc tính KPI; mọi template dùng KPI này dùng chung các thuộc tính đó.' : 'KPI mới ở Draft, không có trọng số; trọng số nhập khi đưa KPI vào template.'}>
      {code && !k && <Skeleton className="h-96 w-full" />}
      {code && kpi.isError && <p className="text-sm text-destructive">Không mở được {code}: {errorText(kpi.error)}</p>}
      {open && (!code || k) && (
        <KpiForm key={k ? `${k.kpi_code}-${k.status}` : `new-${open.mode === 'new' ? open.kra : ''}`}
          initial={k ? kpiToForm(k) : { ...BLANK_KPI, kra_code: open.mode === 'new' ? open.kra ?? null : null }}
          code={k?.kpi_code} status={k?.status} locked={k?.locked_fields} kras={kraOpts} stamps={k}
          kraNote={k ? 'KRA của KPI chọn một lần lúc tạo' : undefined}
          submitLabel={code ? 'Lưu KPI' : 'Tạo KPI'} onSubmit={submit} onCancel={onClose} />
      )}
    </FormDrawer>
  )
}
