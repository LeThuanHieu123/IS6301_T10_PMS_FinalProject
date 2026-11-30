import { type ReactNode, useMemo, useRef, useState } from 'react'
import { Inbox, Plus } from 'lucide-react'
import { fold } from '@/lib/format'
import { useEnter } from '@/lib/motion'
import PageHeader from '@/components/PageHeader'
import NoticeBanner from '@/components/NoticeBanner'
import StatusBadge from '@/components/StatusBadge'
import EmptyState from '@/components/ds/EmptyState'
import FilterBar, { type FilterField } from '@/components/ds/FilterBar'
import FilterCards from '@/components/ds/FilterCards'
import HeaderSelect from '@/components/ds/HeaderSelect'
import PersonCell from '@/components/ds/PersonCell'
import SearchBox from '@/components/ds/SearchBox'
import StatCard from '@/components/ds/StatCard'
import TokenSwatches from '@/components/ds/TokenSwatches'
import { Button } from '@/components/ui/button'
import DataTable from '@/components/ds/DataTable'
import ListPanel from '@/components/ds/ListPanel'
import { DrawerSample, ReadOnlySample, SwitchTableSample } from '@/pages/DesignSystemForms'

/** Sample rows of this page only (made-up people, labelled as samples on screen). */
const SAMPLE = [
  { code: 'MẪU-01', name: 'Nguyễn Hoàng Anh', unit: 'C01', status: 'Active' },
  { code: 'MẪU-02', name: 'Trần Mỹ Linh', unit: 'C02', status: 'Active' },
  { code: 'MẪU-03', name: 'Đặng Quang Minh', unit: 'C01', status: 'Inactive' },
]
const STATUSES = ['Active', 'Inactive', 'New', 'Waiting Approval', 'Rejected']

function Section({ title, note, children }: { title: string; note?: ReactNode; children: ReactNode }) {
  return (
    <section className="space-y-3">
      <div><h2 className="text-base font-semibold">{title}</h2>{note && <p className="text-sm text-muted-foreground">{note}</p>}</div>
      {children}
    </section>
  )
}

/** Demo tools → Design system (CR-008 round 5): every shared piece of the UI on one page, as INC-2..9 must use them.
 *  The rules behind each piece: docs/design/06_UI_Standard.md. */
export default function DesignSystem() {
  const [q, setQ] = useState('')
  const [unit, setUnit] = useState('')
  const [status, setStatus] = useState('')
  const [shown, setShown] = useState(false)
  const [card, setCard] = useState('')
  const [year, setYear] = useState('Y2026')
  const list = useRef<HTMLUListElement>(null)
  useEnter(list, [shown])
  const fields: FilterField[] = [
    { key: 'unit', label: 'Đơn vị', value: unit, onChange: setUnit, options: [{ value: '', label: 'Tất cả' }, { value: 'C01', label: 'C01' }, { value: 'C02', label: 'C02' }] },
    { key: 'status', label: 'Trạng thái', value: status, onChange: setStatus, options: [{ value: '', label: 'Tất cả' }, { value: 'Active', label: 'Active' }, { value: 'Inactive', label: 'Inactive' }] },
  ]
  const rows = useMemo(() => SAMPLE.filter((r) => (!fold(q) || fold(`${r.name} ${r.code}`).includes(fold(q))) && (!unit || r.unit === unit) && (!status || r.status === status)), [q, unit, status])
  return (
    <div className="space-y-8">
      <PageHeader title="Design system" count="Demo tools"
        description="Mọi mảnh giao diện dùng chung, đúng như INC-2 → INC-9 phải dùng. Luật đầy đủ: docs/design/06_UI_Standard.md. Dữ liệu trên trang này là dữ liệu mẫu." />

      <Section title="Màu" note="Rose – Emerald – Indigo (decision 0009 P1). Màu trạng thái riêng, ở lib/status.ts.">
        <TokenSwatches />
      </Section>

      <Section title="Chữ" note="Be Vietnam Pro, thang 12 / 14 / 16 / 24 px; số trong bảng thẳng cột.">
        <div className="space-y-2 rounded-xl border bg-card p-5 shadow-xs">
          <div className="text-2xl font-bold tracking-tight">Tiêu đề trang 24 px, đậm 700</div>
          <div className="text-base font-semibold">Tiêu đề khối 16 px, đậm 600</div>
          <p className="text-sm">Chữ thường 14 px: Người quản lý trực tiếp đã nhận xét ở kỳ đánh giá giữa năm.</p>
          <p className="text-xs text-muted-foreground">Chữ nhỏ 12 px: nhãn ô lọc, dòng phụ trong ô bảng.</p>
        </div>
      </Section>

      <Section title="Nút" note="Một nút chính mỗi vùng. Nút xóa / khóa nền đỏ nhạt, không tô đặc.">
        <div className="flex flex-wrap items-center gap-2 rounded-xl border bg-card p-5 shadow-xs">
          <Button><Plus className="size-4" />Nút chính</Button>
          <Button variant="outline">Nút viền</Button>
          <Button variant="secondary">Nút phụ</Button>
          <Button variant="ghost">Nút chìm</Button>
          <Button variant="destructive">Khóa / xóa</Button>
          <Button variant="link">Đường dẫn</Button>
          <Button size="sm">Nút nhỏ</Button>
        </div>
      </Section>

      <Section title="Bộ lọc và bảng" note="Khung trắng: ô tìm + nút Bộ lọc + nút chính; bảng có # và cột đặt sẵn độ rộng; chân bảng phân trang (CR-013). Trạng thái là badge.">
        <ListPanel toolbar={<FilterBar fields={fields} onReset={() => { setUnit(''); setStatus('') }}
          search={<SearchBox value={q} onChange={setQ} label="Tìm người mẫu" placeholder="Tìm theo tên hoặc mã" />}
          aside={<Button><Plus className="size-4" />Hành động chính</Button>} />}>
          {rows.length === 0
            ? <EmptyState bare icon={Inbox} title="Không có dòng nào khớp" text="Thử bỏ bớt bộ lọc hoặc đổi từ khóa tìm." />
            : <DataTable<(typeof SAMPLE)[number]> label="Bảng mẫu" rows={rows} rowKey={(r) => r.code} columns={[
                { key: 'p', header: 'Nhân viên', cell: (r) => <PersonCell name={r.name} sub={<span className="font-mono">{r.code}</span>} /> },
                { key: 'u', header: 'Đơn vị', width: '8rem', cell: (r) => r.unit },
                { key: 's', header: 'Trạng thái', width: '9rem', cell: (r) => <StatusBadge status={r.status} /> },
              ]} />}
        </ListPanel>
      </Section>

      <Section title="Form trong drawer" note="Mọi form tạo / sửa / clone mở drawer bên phải (CR-013): tiêu đề, một câu mô tả, nhãn trên ô, lỗi dưới ô; đáy dính: Hủy rồi nút chính ghi đúng việc. Ô ngày mặc định là ngày hệ thống.">
        <DrawerSample />
      </Section>

      <Section title="Công tắc và thao tác theo dòng" note="Công tắc có nhãn, báo toast sau khi đổi. Thao tác của dòng nằm trong nút ⋮ (chữ kèm icon, Xóa / Khóa màu đỏ ở cuối).">
        <SwitchTableSample />
      </Section>

      <Section title="Trường chỉ đọc" note="Cặp nhãn – giá trị, không dùng ô nhập bị khóa. Ngày dạng dd/mm/yyyy.">
        <ReadOnlySample />
      </Section>

      <Section title="Trạng thái" note="Ở mọi nơi (bảng, thẻ, đầu trang chi tiết): badge có chấm màu và chữ (CR-013).">
        <div className="flex flex-wrap items-center gap-x-6 gap-y-3 rounded-xl border bg-card p-5 shadow-xs">
          {STATUSES.map((s) => <StatusBadge key={s} status={s} />)}
        </div>
      </Section>

      <Section title="Thanh thông báo" note="Decision 0028 B7: icon, tiêu đề đậm, mỗi ý một dòng, nút X. Màu cùng nghĩa với màu trạng thái: xanh dương là thông tin / nhắc hạn, hổ phách là cảnh báo, đỏ là lỗi / chặn. Màu khai báo ở lib/status.ts (NOTICE_CLASS).">
        <div className="space-y-3">
          <NoticeBanner tone="info" title="Hạn đánh giá Mid-Year" onClose={() => undefined}><p>Tự đánh giá: trước 15/07/2026 (hạn để nhắc)</p><p>Submit được tới hết 31/07/2026</p></NoticeBanner>
          <NoticeBanner tone="warning" title="Chưa đủ mục tiêu"><p>Goal sheet còn 2 KPI chưa có target.</p></NoticeBanner>
          <NoticeBanner tone="danger" title="Không Submit được"><p>Mid-Year đã đóng ngày 31/07/2026.</p></NoticeBanner>
        </div>
      </Section>

      <Section title="Thẻ số liệu" note="Số luôn lấy từ backend; các số dưới đây chỉ là ví dụ.">
        <div className="grid gap-3 sm:grid-cols-3">
          <StatCard label="Goal sheet đã duyệt (ví dụ)" value="42" hint="trên 56 goal sheet" />
          <StatCard label="Đã tự đánh giá (ví dụ)" value="76%" hint="Mid-Year" />
          <StatCard label="Quá hạn (ví dụ)" value="3" hint="cần nhắc" />
        </div>
      </Section>

      <Section title="Thẻ số bấm để lọc" note="Decision 0024 B3: bấm thẻ thì danh sách dưới chỉ còn dòng của thẻ đó, bấm lại để bỏ lọc. Thẻ ca hiếm (đỏ) chỉ hiện khi có. Số dưới đây chỉ là ví dụ.">
        <FilterCards label="Ví dụ thẻ lọc" value={card} onChange={setCard} items={[
          { value: '', label: 'Tất cả nhân viên (ví dụ)', count: 20, hint: 'kể cả 1 người không được giao' },
          { value: 'a', label: 'Assigned (ví dụ)', count: 4, hint: 'đã giao, chờ nộp' },
          { value: 'b', label: 'Đã nộp mục tiêu (ví dụ)', count: 15, hint: 'Goal Submitted trở đi' },
          { value: 'c', label: 'Không được giao (ví dụ)', count: 1, tone: 'danger', hint: 'tới sau ngày đóng Mid-Year' },
        ]} />
      </Section>

      <Section title="Bộ chọn đầu trang" note="Decision 0024 B1: ô chọn hiện chính giá trị đang chọn (tên chu kỳ, campus), không có nhãn bên ngoài; đặt bên phải tiêu đề trang.">
        <div className="flex flex-wrap gap-2 rounded-xl border bg-card p-5 shadow-xs">
          <HeaderSelect label="Chu kỳ (ví dụ)" value={year} onChange={setYear}
            options={[{ code: 'Y2026', name: 'Appraisal Year 2026' }, { code: 'Y2025', name: 'Appraisal Year 2025' }]} />
        </div>
      </Section>

      <Section title="Màn hình trống" note="Nói vì sao trống và làm gì tiếp.">
        <EmptyState icon={Inbox} title="Chưa có policy nào" text="Bấm Tạo policy để bắt đầu." action={<Button size="sm"><Plus className="size-4" />Tạo policy</Button>} />
      </Section>

      <Section title="Chuyển động (GSAP)" note="Chỉ để trả lời một thao tác, 150 - 200 ms, tắt khi máy bật giảm chuyển động. Code ở lib/motion.ts.">
        <div className="space-y-3 rounded-xl border bg-card p-5 shadow-xs">
          <Button variant="outline" aria-expanded={shown} onClick={() => setShown(!shown)}>{shown ? 'Thu lại' : 'Mở danh sách'}</Button>
          {shown && (
            <ul ref={list} className="space-y-1 text-sm">
              {['Mở menu con', 'Mở bảng Bộ lọc', 'Thêm chip lọc'].map((t) => <li key={t} className="rounded-md bg-muted px-3 py-2">{t}</li>)}
            </ul>
          )}
        </div>
      </Section>
    </div>
  )
}
