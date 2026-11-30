import { type CSSProperties, Fragment, type ReactNode, useEffect, useRef, useState } from 'react'
import { ChevronDown, ChevronRight } from 'lucide-react'
import { FOCUS_RING } from '@/lib/focus'
import { openOnDouble } from '@/lib/openRow'
import { useStickyColumns } from '@/lib/useStickyColumns'
import Pager, { PAGE_SIZES } from '@/components/ds/Pager'
import StickyScrollbar from '@/components/ds/StickyScrollbar'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

/** One column. `width`: the least width; short values (chips, dates, codes, status) stay on one line and the column grows
 *  to fit them. No `width`: the name column, it takes the room left and may wrap. `wrap`: other long text that may wrap. */
export type Column<T> = { key: string; header: ReactNode; width?: string; align?: 'left' | 'center'; wrap?: boolean; cell: (row: T) => ReactNode }
/** Rows that open in place (2.1: a KRA opens its KPI cards right under it). */
export type Expand<T> = { isOpen: (r: T) => boolean; toggle: (r: T) => void; render: (r: T) => ReactNode; label: (r: T) => string }

type Props<T> = {
  label: string                       // names the table for screen readers
  rows: T[]
  columns: Column<T>[]
  rowKey: (r: T) => string
  actions?: (r: T) => ReactNode       // the "Thao tác" column (switch if any, then ⋮), last
  expand?: Expand<T>
  lock?: number                       // data columns that stay in view on the left when the table scrolls sideways
  paged?: boolean                     // false: no page foot (short tables inside a tab)
  resetKey?: unknown                  // back to page 1 when it changes (search, filters, status tab)
  rowClass?: (r: T) => string | undefined   // a mark on a row (red tint of a KPI the Submit refused, CR-025)
  onOpen?: (r: T) => void             // double-click on a row = "Xem chi tiết" (decision 0027 B4); the same place as ⋮ → Xem chi tiết
}

const ALIGN = { left: 'text-left', center: 'text-center' }
const LINE = 'border-b'                                      // lines on the cells: a locked cell keeps its line (CR-016)
// short values on one line; a chip longer than 10rem ends in "…" (full text on hover, ChipList title)
// # and Thao tác: centred, 8 px side padding (their content is small; leaves room for the data columns)
const NARROW = 'px-2 text-center'
const ONE_LINE = '[&_[data-chips]]:flex-nowrap [&_[data-chips]>span]:max-w-40'

/** The one table of PMS lists (CR-013, CR-016; standard section 6): `#` first, then the name, data, Tạo, Cập nhật, Status,
 *  and "Thao tác" last; same 14 px and padding in header and cells; page foot "Hiển thị 1 - 10 / 70" (numbers run over
 *  the whole list). Short values never wrap while there is room; when the columns do not fit, the frame scrolls sideways
 *  with `#` + the first `lock` data columns locked on the left and "Thao tác" locked on the right; its scrollbar stays at
 *  the bottom of the screen (StickyScrollbar, decision 0024 B5). Double-click on a row calls `onOpen` (decision 0027 B4). */
export default function DataTable<T>({ label, rows, columns, rowKey, actions, expand, lock = 1, paged = true, resetKey, onOpen, rowClass }: Props<T>) {
  const [page, setPage] = useState(0)
  const [size, setSize] = useState(PAGE_SIZES[0])
  useEffect(() => setPage(0), [rows.length, resetKey])
  const start = paged ? page * size : 0
  const shown = paged ? rows.slice(start, start + size) : rows
  const span = columns.length + 1 + (expand ? 1 : 0) + (actions ? 1 : 0)
  const lead = (expand ? 1 : 0) + 1                          // the open button and #
  const locked = lead + Math.min(lock, columns.length)
  const table = useRef<HTMLTableElement>(null)
  useStickyColumns(table, locked, rows, `${start}|${size}`)
  // i = place of the cell in the row; the last locked one on the left carries the edge line while scrolling
  const pin = (i: number): { className: string; style?: CSSProperties } => (i < locked
    ? { className: `cell-lock${i === locked - 1 ? ' cell-lock-l' : ''}`, style: { left: `var(--lock-${i})` } } : { className: '' })
  const right = { className: 'cell-lock cell-lock-r', style: { right: 0 } }
  const free = (c: Column<T>) => !c.width || c.wrap
  return (
    <>
      <Table ref={table} bare aria-label={label} className="border-separate border-spacing-0">
        <colgroup>
          {expand && <col style={{ width: '3rem' }} />}
          <col style={{ width: '3.5rem' }} />
          {columns.map((c) => <col key={c.key} style={c.width ? { width: c.width } : undefined} />)}
          {actions && <col style={{ width: '5.5rem' }} />}
        </colgroup>
        <TableHeader className="[&_tr]:border-0">
          <TableRow>
            {expand && <TableHead style={pin(0).style} className={`${LINE} px-2 ${pin(0).className}`}><span className="sr-only">Mở / thu</span></TableHead>}
            <TableHead style={pin(lead - 1).style} className={`${LINE} ${NARROW} ${pin(lead - 1).className}`}>#</TableHead>
            {columns.map((c, j) => {
              const p = pin(lead + j)
              return <TableHead key={c.key} style={p.style} className={`${LINE} ${ALIGN[c.align ?? 'left']} ${p.className}`}>{c.header}</TableHead>
            })}
            {actions && <TableHead style={right.style} className={`${LINE} ${NARROW} ${right.className}`}>Thao tác</TableHead>}
          </TableRow>
        </TableHeader>
        <TableBody className="[&_tr]:border-0 [&_tr:last-child>td]:border-b-0">
          {shown.map((r, i) => {
            const open = !!expand?.isOpen(r)
            const Chevron = open ? ChevronDown : ChevronRight
            return (
              <Fragment key={rowKey(r)}>
                <TableRow data-state={open ? 'selected' : undefined} className={rowClass?.(r)} onDoubleClick={openOnDouble(onOpen && (() => onOpen(r)))}>
                  {expand && (
                    <TableCell style={pin(0).style} className={`${LINE} px-2 text-center ${pin(0).className}`}>
                      <button type="button" aria-expanded={open} aria-label={`${open ? 'Thu' : 'Mở'} ${expand.label(r)}`} onClick={() => expand.toggle(r)}
                        className={`inline-grid size-8 place-items-center rounded-md text-muted-foreground hover:bg-accent hover:text-foreground ${FOCUS_RING}`}>
                        <Chevron className="size-4" aria-hidden />
                      </button>
                    </TableCell>
                  )}
                  <TableCell style={pin(lead - 1).style} className={`${LINE} ${NARROW} text-muted-foreground tabular-nums ${pin(lead - 1).className}`}>{start + i + 1}</TableCell>
                  {columns.map((c, j) => {
                    const p = pin(lead + j)
                    return (
                      <TableCell key={c.key} style={p.style} className={`${LINE} ${ALIGN[c.align ?? 'left']} ${p.className} ${free(c) ? 'whitespace-normal break-words' : ONE_LINE}`}>
                        {/* text that may wrap keeps its least width, or a squeezed table would wrap it word by word */}
                        {free(c) ? <div className={c.width ? undefined : 'cell-name'} style={c.width ? { minWidth: c.width } : undefined}>{c.cell(r)}</div> : c.cell(r)}
                      </TableCell>
                    )
                  })}
                  {actions && <TableCell style={right.style} className={`${LINE} ${NARROW} ${right.className}`}>{actions(r)}</TableCell>}
                </TableRow>
                {open && (
                  <TableRow className="hover:bg-transparent">
                    <TableCell colSpan={span} className={`${LINE} bg-muted/50 p-0 whitespace-normal`}>
                      {/* stays in the frame while the table scrolls sideways (CR-016 mục 4) */}
                      <div className="sticky left-0 px-6 py-5" style={{ width: 'var(--view-w, 100%)' }}>{expand!.render(r)}</div>
                    </TableCell>
                  </TableRow>
                )}
              </Fragment>
            )
          })}
        </TableBody>
      </Table>
      <StickyScrollbar table={table} />
      {paged && <Pager page={page} size={size} total={rows.length} onPage={setPage} onSize={(s) => { setSize(s); setPage(0) }} />}
    </>
  )
}
