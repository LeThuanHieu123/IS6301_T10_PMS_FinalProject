import { ChevronLeft, ChevronRight } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

type Props = { page: number; size: number; total: number; onPage: (p: number) => void; onSize: (s: number) => void }

export const PAGE_SIZES = [10, 20, 50]

/** Pages to show: first, last, the current one and its neighbours; gaps become "…". Pages count from 0. */
function pages(count: number, at: number): (number | 'gap')[] {
  const keep = [...new Set([0, count - 1, at - 1, at, at + 1])].filter((p) => p >= 0 && p < count).sort((a, b) => a - b)
  return keep.flatMap((p, i) => (i > 0 && p - keep[i - 1] > 1 ? ['gap' as const, p] : [p]))
}

/** Foot of every list (CR-013): "Hiển thị 1 - 10 / 70", page buttons, rows per page (10 / 20 / 50). */
export default function Pager({ page, size, total, onPage, onSize }: Props) {
  const count = Math.max(1, Math.ceil(total / size))
  const from = total === 0 ? 0 : page * size + 1
  const to = Math.min(total, (page + 1) * size)
  return (
    <div className="flex flex-wrap items-center justify-between gap-3 border-t px-4 py-3 text-sm">
      <span className="text-muted-foreground tabular-nums">Hiển thị {from} - {to} / {total}</span>
      <nav aria-label="Phân trang" className="flex items-center gap-1">
        <Button size="icon-sm" variant="ghost" aria-label="Trang trước" disabled={page === 0} onClick={() => onPage(page - 1)}><ChevronLeft className="size-4" /></Button>
        {pages(count, page).map((p, i) => (p === 'gap'
          ? <span key={`gap-${i}`} aria-hidden className="px-1 text-muted-foreground">…</span>
          : <Button key={p} size="icon-sm" variant={p === page ? 'default' : 'ghost'} aria-label={`Trang ${p + 1}`}
              aria-current={p === page ? 'page' : undefined} className="tabular-nums" onClick={() => onPage(p)}>{p + 1}</Button>))}
        <Button size="icon-sm" variant="ghost" aria-label="Trang sau" disabled={page >= count - 1} onClick={() => onPage(page + 1)}><ChevronRight className="size-4" /></Button>
      </nav>
      <Select value={String(size)} onValueChange={(v) => onSize(Number(v))}>
        <SelectTrigger size="sm" aria-label="Số dòng mỗi trang" className="w-28"><SelectValue /></SelectTrigger>
        <SelectContent>{PAGE_SIZES.map((s) => <SelectItem key={s} value={String(s)}>{s} / trang</SelectItem>)}</SelectContent>
      </Select>
    </div>
  )
}
