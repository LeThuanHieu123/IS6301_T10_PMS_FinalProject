// One way to run a write on a template (rubric, publish, revoke, delete): toast of the result, reload of the template
// data, and for a stale revision (DR-05: someone else saved first) a toast that offers to reload the page.
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { type ApiError, errorText } from '@/data/api'

export function useTemplateWrite() {
  const qc = useQueryClient()
  return async <T>(call: Promise<{ data?: T; error?: unknown }>, done: string): Promise<{ data?: T; error?: unknown }> => {
    const r = await call
    if (r.error) {
      const stale = (r.error as ApiError).code === 'DR-05'
      toast.error(errorText(r.error), stale ? { action: { label: 'Tải lại', onClick: () => window.location.reload() }, duration: 10000 } : undefined)
    } else {
      toast.success(done)
    }
    ;['template', 'templates', 'template-history', 'kpis', 'kpi', 'campus-requests', 'campus-request'].forEach((k) => qc.invalidateQueries({ queryKey: [k] }))
    return r
  }
}
