import { type KpiIn, checkKpi } from '@/data/library'
import FormDrawer from '@/components/ds/FormDrawer'
import KpiForm, { BLANK_KPI } from '@/components/library/KpiForm'

type Props = { kra: { code: string; name: string } | null; onAdd: (v: KpiIn) => void; onClose: () => void }

/** "Tạo KPI mới" inside a template (BR-03.3): the same fields as the KPI form of 2.1, KRA fixed to the block. The
 *  backend checks the fields now (nothing saved); the KPI goes into the library as Draft when the template is saved.
 *  A second drawer on top of the template drawer, so the template being edited is not left half saved (standard 9). */
export default function NewKpiDrawer({ kra, onAdd, onClose }: Props) {
  const submit = async (v: KpiIn) => {
    const r = await checkKpi(v)
    if (!r.error) { onAdd(v); onClose() }
    return r
  }
  return (
    <FormDrawer open={!!kra} onClose={onClose} title={`Tạo KPI mới trong ${kra?.code ?? ''}`}
      description='KPI vào library ở Draft khi bấm "Lưu template", không kèm trọng số; kích hoạt KPI trước khi Publish.'>
      {kra && (
        <KpiForm initial={{ ...BLANK_KPI, kra_code: kra.code }} kras={[{ value: kra.code, label: `${kra.code} ${kra.name}` }]}
          kraNote="KRA theo khối đang thêm KPI" submitLabel="Thêm vào template" onSubmit={submit} onCancel={onClose} />
      )}
    </FormDrawer>
  )
}
