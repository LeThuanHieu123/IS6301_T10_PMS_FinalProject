// Kích hoạt or Hủy kích hoạt a KPI (Draft / Inactive → Active, Active → Inactive) or a KRA (Active ↔ Inactive) from the 2.1
// list, the KPI page or a template line, with the same messages everywhere: the normal on / off of the library (BR-42.1,
// decision 0014 B2). The backend refuses Inactive while the KPI (or a KPI of the KRA) is in a Published template (BR-42.2).
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { activateKpi, activateKra, inactivateKpi, inactivateKra } from '@/data/library'

type To = 'activate' | 'inactivate'

function useLibraryStatus(on: (code: string) => Promise<{ error?: unknown }>, off: (code: string) => Promise<{ error?: unknown }>) {
  const qc = useQueryClient()
  return async (code: string, to: To) => {
    const { error } = to === 'activate' ? await on(code) : await off(code)
    if (error) toast.error(errorText(error))
    else toast.success(to === 'activate' ? `Đã kích hoạt ${code} (Active)` : `Đã hủy kích hoạt ${code} (Inactive)`)
    ;['kras', 'kpis', 'kpi', 'template', 'templates'].forEach((k) => qc.invalidateQueries({ queryKey: [k] }))
  }
}

export const useKpiStatus = () => useLibraryStatus(activateKpi, inactivateKpi)

export const useKraStatus = () => useLibraryStatus(activateKra, inactivateKra)
