import { memo, useMemo, useState } from 'react'
import type { CommentOut, MidYear } from '@/data/midyear'
import { flatKpis } from '@/lib/review'
import CountBadge from '@/components/ds/CountBadge'
import CommentPane from '@/components/midyear/CommentPane'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from '@/components/ui/sheet'

type Props = { b: MidYear; open: boolean; onClose: () => void; onDone: (b: MidYear) => void; onOpenKpi: (code: string) => void }

const ALL = 'all'
const GENERAL = 'general'

/** The drawer "Comment" opened from the button at the top (decision 0027 B8, CR-025 mục G): every comment of the goal sheet,
 *  or only the comments chung, or those of one KPI (chosen in the filter, with their numbers). Each root comment of a
 *  KPI carries its KPI chip: pressing it closes this drawer and opens the drawer of that KPI on its tab Comment. The box
 *  writes into the KPI being filtered; with "Tất cả" or "Comment chung" it writes a comment chung, and says so. */
function CommentDrawer({ b, open, onClose, onDone, onOpenKpi }: Props) {
  const [filter, setFilter] = useState(ALL)
  const flat = flatKpis(b)
  const items = useMemo(() => {
    const roots: CommentOut[] = [...b.comments, ...flat.flatMap((x) => x.kpi.comments)]
    const chosen = filter === ALL ? roots : roots.filter((c) => (filter === GENERAL ? c.kpi_code === null : c.kpi_code === filter))
    return [...chosen].sort((a, c) => a.id - c.id)                 // the order they were written (ids grow with time)
  }, [b, filter]) // eslint-disable-line react-hooks/exhaustive-deps
  const kpi = filter !== ALL && filter !== GENERAL ? filter : null
  return (
    <Sheet open={open} onOpenChange={(o) => !o && onClose()}>
      <SheetContent side="right" className="w-full gap-0 p-0 data-[side=right]:w-full data-[side=right]:sm:max-w-3xl">
        <SheetHeader className="space-y-3 border-b px-8 py-5 pr-14">
          <SheetTitle className="flex items-center gap-2 text-lg font-semibold">Comment<CountBadge n={b.counts.comments} /></SheetTitle>
          <SheetDescription className="sr-only">Comment chung và comment theo từng KPI của {b.goal_sheet_id}</SheetDescription>
          <Select value={filter} onValueChange={setFilter}>
            <SelectTrigger className="w-full" aria-label="Lọc comment"><SelectValue /></SelectTrigger>
            <SelectContent>
              <SelectItem value={ALL}>Tất cả ({b.counts.comments})</SelectItem>
              <SelectItem value={GENERAL}>Comment chung ({b.counts.general})</SelectItem>
              {flat.map(({ kpi: k }) => <SelectItem key={k.kpi_code} value={k.kpi_code}>{k.kpi_code} · {k.kpi_name} ({k.comment_count})</SelectItem>)}
            </SelectContent>
          </Select>
        </SheetHeader>
        <CommentPane b={b} kpi={kpi} items={items} onDone={onDone} hint={kpi ? undefined : 'Gửi vào Comment chung'}
          empty={filter === ALL ? 'Chưa có comment nào.' : 'Chưa có comment nào ở mục này.'}
          chip={(c) => (c.kpi_code
            ? <button type="button" onClick={() => onOpenKpi(c.kpi_code!)} aria-label={`Mở KPI ${c.kpi_code}`}
                className="inline-flex h-6 items-center rounded-full bg-muted px-2.5 font-mono text-xs font-medium hover:bg-accent focus-visible:outline-2 focus-visible:outline-ring">{c.kpi_code}</button>
            : <span className="inline-flex h-6 items-center rounded-full bg-secondary px-2.5 text-xs font-medium text-secondary-foreground">Chung</span>)} />
      </SheetContent>
    </Sheet>
  )
}

// memo: typing in a KPI drawer re-renders the page, not this part (CR-028 mục 6)
export default memo(CommentDrawer)
