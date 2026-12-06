import { useState } from 'react'
import type { RequestDetail, RequestLine } from '@/data/campus'
import DataTable from '@/components/ds/DataTable'
import ListPanel from '@/components/ds/ListPanel'
import RowActions from '@/components/ds/RowActions'
import RubricGrid from '@/components/template/RubricGrid'
import { Dialog, DialogBody, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/components/ui/dialog'

const NOTE_TONE: Record<string, string> = { 'Mới đề xuất': 'text-tertiary', 'Giữ giá trị đang dùng': 'text-foreground', 'Đã duyệt trước': 'text-muted-foreground' }

/** "Tóm tắt thay đổi" (tab Thông tin) of a request (Data_Dictionary Campus Request change_lines, BR-11.1): one line per item where the
 *  campus differs from the bản gốc: Old = bản gốc of the Global Version áp dụng, New = the campus (brief INC-04), what the line is
 *  (Mới đề xuất / Giữ giá trị đang dùng / Đã duyệt trước) and the reject reason of that line. A rubric line (or a KPI the
 *  campus adds) has ⋮ "Xem rubric": both rubrics side by side in a read-only popup. */
export default function RequestLines({ r }: { r: RequestDetail }) {
  const [open, setOpen] = useState<RequestLine | null>(null)
  const rejected = r.lines.some((x) => x.reject_reason)
  return (
    <ListPanel>
      <DataTable<RequestLine> label={`Các dòng thay đổi của ${r.req_code}`} rows={r.lines} rowKey={(x) => x.key} paged={false}
        columns={[
          { key: 'item', header: 'Thay đổi', cell: (x) => <span className="font-medium">{x.item}</span> },
          { key: 'old', header: `Bản gốc v${r.base_version}`, width: '12rem', wrap: true, cell: (x) => <span className="text-muted-foreground">{x.old ?? '—'}</span> },
          { key: 'new', header: `Đề xuất của ${r.org_code}`, width: '14rem', wrap: true, cell: (x) => x.new ?? '—' },
          { key: 'note', header: 'Ghi nhận', width: '11rem', cell: (x) => <span className={NOTE_TONE[x.note ?? ''] ?? ''}>{x.note}</span> },
          ...(rejected ? [{ key: 'why', header: 'Lý do từ chối', width: '12rem', wrap: true, cell: (x: RequestLine) => x.reject_reason ?? '—' }] : []),
        ]}
        actions={(x) => <RowActions label={x.item} actions={x.rubric_new ? [{ key: 'rubric', label: 'Xem rubric', onClick: () => setOpen(x) }] : []} />} />
      <Dialog open={!!open} onOpenChange={(o) => !o && setOpen(null)}>
        <DialogContent className="sm:max-w-6xl">
          {open?.rubric_new && (
            <>
              <DialogHeader>
                <DialogTitle>{open.item}: {r.org_code} đề xuất</DialogTitle>
                <DialogDescription>{open.new}</DialogDescription>
              </DialogHeader>
              <DialogBody className={`grid gap-6 space-y-0 ${open.rubric_old ? 'xl:grid-cols-2' : ''}`}>
                {open.rubric_old && (
                  <section aria-label="Rubric bản gốc" className="space-y-2">
                    <h3 className="text-base font-semibold">Bản gốc v{r.base_version}</h3>
                    <RubricGrid rubric={open.rubric_old} progressType={open.progress_type ?? ''} unit={open.unit} />
                  </section>
                )}
                <section aria-label={`Rubric đề xuất của ${r.org_code}`} className="space-y-2">
                  <h3 className="text-base font-semibold">Đề xuất của {r.org_code}</h3>
                  <RubricGrid rubric={open.rubric_new} progressType={open.progress_type ?? ''} unit={open.unit} />
                </section>
              </DialogBody>
            </>
          )}
        </DialogContent>
      </Dialog>
    </ListPanel>
  )
}
