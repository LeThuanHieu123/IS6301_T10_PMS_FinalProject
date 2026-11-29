import { useEffect, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText, fieldErrors } from '@/data/api'
import { type KraRow, createKra, saveKra } from '@/data/library'
import { CODE_PLACEHOLDER } from '@/lib/field'
import FormDrawer, { FormActions } from '@/components/ds/FormDrawer'
import FormField from '@/components/ds/FormField'
import RichTextEditor from '@/components/ds/RichTextEditor'
import { StampFields } from '@/components/ds/Stamps'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'

/** Tạo KRA (open = 'new') or Sửa a KRA: name and Mô tả (CR-015 mục 4, có định dạng, không bắt buộc). A KRA has no weight
 *  and no rubric (BR-03.1); Active / Inactive by Kích hoạt / Hủy kích hoạt (decision 0014 B2). The code and người /
 *  thời gian tạo, cập nhật are made by the system on save (DR-44, CR-015 mục 3): read-only fields. */
export default function KraDrawer({ open, onClose }: { open: KraRow | 'new' | null; onClose: () => void }) {
  const qc = useQueryClient()
  const editing = open && open !== 'new' ? open : null
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})
  useEffect(() => { setName(editing?.kra_name ?? ''); setDescription(editing?.description ?? ''); setErrors({}) }, [open]) // eslint-disable-line react-hooks/exhaustive-deps
  const save = async () => {
    const body = { kra_name: name, description }
    const r = editing ? await saveKra(editing.kra_code, body) : await createKra(body)
    if (r.error) {
      const f = fieldErrors(r.error)
      setErrors(Object.keys(f).length ? f : { kra_name: errorText(r.error) })
      return
    }
    toast.success(editing ? `Đã lưu ${editing.kra_code}` : `Đã tạo ${r.data?.kra_code}`)
    qc.invalidateQueries({ queryKey: ['kras'] })
    qc.invalidateQueries({ queryKey: ['kpis'] })
    onClose()
  }
  const msg = (f: string) => (errors[f] ? `kd-${f}-msg` : undefined)
  return (
    <FormDrawer open={!!open} onClose={onClose} title={editing ? `Sửa ${editing.kra_code}` : 'Tạo KRA'}
      description="KRA trong library không có trọng số và rubric; trọng số nhập khi đưa KRA vào template.">
      <div className="grid gap-4">
        <div className="grid gap-4 sm:grid-cols-2">
          <FormField id="kd-code" label="Mã KRA">
            <Input id="kd-code" disabled className="font-mono" value={editing?.kra_code ?? ''} placeholder={CODE_PLACEHOLDER} />
          </FormField>
          <FormField id="kd-status" label="Status" note={editing ? 'Đổi bằng Kích hoạt / Hủy kích hoạt' : 'KRA mới ở Active'}>
            <Input id="kd-status" disabled value={editing?.status ?? 'Active'} aria-describedby="kd-status-msg" />
          </FormField>
        </div>
        <FormField id="kd-name" label="Tên KRA" required error={errors.kra_name}>
          <Input id="kd-name" maxLength={100} value={name} aria-invalid={!!errors.kra_name} aria-describedby={msg('kra_name')} onChange={(e) => setName(e.target.value)} />
        </FormField>
        <FormField id="kd-description" label="Mô tả" error={errors.description}>
          <RichTextEditor id="kd-description" max={1000} value={description} onChange={setDescription}
            aria-invalid={!!errors.description} aria-describedby={msg('description')} />
        </FormField>
        <StampFields idPrefix="kd" value={editing} />
      </div>
      <FormActions>
        <Button variant="outline" onClick={onClose}>Hủy</Button>
        <Button onClick={save}>{editing ? 'Lưu KRA' : 'Tạo KRA'}</Button>
      </FormActions>
    </FormDrawer>
  )
}
