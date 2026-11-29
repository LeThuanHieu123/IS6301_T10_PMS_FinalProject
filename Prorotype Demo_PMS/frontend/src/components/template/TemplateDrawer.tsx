import { useNavigate } from 'react-router'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { type ApiError, errorText } from '@/data/api'
import { type TemplateIn, createTemplate, saveTemplate, useTemplate } from '@/data/templates'
import { fromTemplate } from '@/lib/templateDraft'
import FormDrawer from '@/components/ds/FormDrawer'
import TemplateEditor from '@/components/template/TemplateEditor'
import { Skeleton } from '@/components/ui/skeleton'

/** What the drawer opens: a new template, or the template to edit (Draft / Revoked: BR-38.3). */
export type TemplateDrawerOpen = { mode: 'new' } | { mode: 'edit'; code: string } | null

/** Tạo template / Sửa template of menu 2.2 in a wide drawer (decision 0013 A3). A new template is Draft, version 1, code
 *  TPL-<n>, and opens on its page after saving; each KPI line gets its default rubric on save (BR-04.1). A save with an
 *  old revision (someone else saved first, DR-05) is refused: the toast offers to reload. */
export default function TemplateDrawer({ open, onClose }: { open: TemplateDrawerOpen; onClose: () => void }) {
  const code = open?.mode === 'edit' ? open.code : undefined
  const q = useTemplate(code)
  const t = code ? q.data : undefined
  const navigate = useNavigate()
  const qc = useQueryClient()
  const submit = async (form: TemplateIn) => {
    const r = t ? await saveTemplate(t.template_code, form) : await createTemplate(form)
    if (r.error) {
      const stale = (r.error as ApiError).code === 'DR-05'
      toast.error(errorText(r.error), stale ? { action: { label: 'Tải lại', onClick: () => window.location.reload() }, duration: 10000 } : undefined)
    } else {
      toast.success(t ? `Đã lưu ${t.template_code}` : `Đã tạo ${r.data?.template_code} (Draft)`)
      ;['templates', 'template', 'template-history', 'kpis', 'kpi'].forEach((k) => qc.invalidateQueries({ queryKey: [k] }))
      onClose()
      if (!t) navigate(`/library/templates/${r.data!.template_code}`)
    }
    return r
  }
  const blocked = t && !t.allowed_actions.includes('edit') ? t.blocked.edit ?? `Không sửa được ${t.template_code}` : null
  return (
    <FormDrawer open={!!open} onClose={onClose} size="lg" title={code ? `Sửa ${code}` : 'Tạo template'}
      description="Lưu được khi tổng trọng số chưa đủ 100%; Publish thì phải đủ (BR-02).">
      {code && q.isLoading && <Skeleton className="h-96 w-full" />}
      {code && q.isError && <p className="text-sm text-destructive">Không mở được {code}: {errorText(q.error)}</p>}
      {blocked && <p className="text-sm text-destructive">{blocked}</p>}
      {open && (!code || (t && !blocked)) && (
        <TemplateEditor key={t?.revision ?? 'new'} initial={t ? fromTemplate(t) : { template_name: '', designation_codes: [], applicable_campus_codes: [], description: '', kras: [] }}
          code={t?.template_code} version={t?.version ?? null} status={t?.status ?? 'Draft'} revision={t?.revision} stamps={t}
          submitLabel={t ? 'Lưu template' : 'Tạo template'} onSubmit={submit} onCancel={onClose} />
      )}
    </FormDrawer>
  )
}
