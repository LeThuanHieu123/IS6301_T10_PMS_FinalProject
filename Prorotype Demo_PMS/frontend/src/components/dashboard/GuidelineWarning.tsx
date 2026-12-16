import NoticeBanner from '@/components/NoticeBanner'
import type { DashboardTable } from '@/data/dashboard'
import { distinct, num, numText, pctText, pick, type Cell } from '@/lib/dashboardData'
import { LINE } from '@/lib/norm'

const LINE_ORDER = [LINE.final, LINE.actual]

function devText(dev: number): string {
  const sign = dev > 0 ? '+' : dev < 0 ? '−' : ''
  return `${sign}${numText(Math.abs(dev))}`
}

function warnLine(t: DashboardTable, r: Cell[], line: string): string {
  const level = String(pick(t, r, 'Mức') ?? '')
  const idealN = Math.round(num(pick(t, r, 'Ideal (nhân viên)')) ?? 0)
  const idealPct = pctText(num(pick(t, r, 'Ideal (%)')))
  const realN = Math.round(num(pick(t, r, 'Thực tế (nhân viên)')) ?? 0)
  const realPct = pctText(num(pick(t, r, 'Thực tế (%)')))
  const dev = num(pick(t, r, 'Lệch (điểm phần trăm)')) ?? 0
  const series = line === LINE.final ? 'Final' : 'Actual'
  return `${level}: Ideal ${idealN} nhân viên (${idealPct}) · ${series} ${realN} nhân viên (${realPct}) · lệch ${devText(dev)} điểm phần trăm`
}

/** Guideline warning block for Overview and D7 (BR-27.2, CR-037): same shape as menu 4 (`BoardTab.tsx` `warnLine`),
 *  grouped by series (Final first when present) and by year only when D7 compares two cycles. */
export default function GuidelineWarning({ table: t }: { table: DashboardTable }) {
  if (!t.rows.length) return <NoticeBanner tone="info" title="Không có mức nào lệch guideline" />
  const years = distinct(t, 'Năm')
  const multiYear = years.length > 1
  const groups: { key: string; heading: string; line: string; rows: Cell[][] }[] = []
  for (const year of years) {
    const yearRows = t.rows.filter((r) => String(pick(t, r, 'Năm') ?? '') === year)
    const lines = [...new Set(yearRows.map((r) => String(pick(t, r, 'Đường') ?? '')))].sort((a, b) => {
      const ia = LINE_ORDER.indexOf(a as (typeof LINE_ORDER)[number])
      const ib = LINE_ORDER.indexOf(b as (typeof LINE_ORDER)[number])
      return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib)
    })
    for (const line of lines) {
      const heading = multiYear ? `${year} · ${line}` : line
      groups.push({ key: `${year}|${line}`, heading, line, rows: yearRows.filter((r) => String(pick(t, r, 'Đường') ?? '') === line) })
    }
  }
  return (
    <NoticeBanner tone="warning" title={`${t.rows.length} mức lệch guideline`}>
      <p className="text-xs text-muted-foreground">Ngoài mức lệch cho phép của từng mức.</p>
      <div className="space-y-2 pt-1">
        {groups.map((g) => (
          <div key={g.key} className="space-y-0.5">
            <p className="text-xs font-semibold">{g.heading}</p>
            <ul className="space-y-0.5">
              {g.rows.map((r, i) => <li key={i} className="tabular-nums">{warnLine(t, r, g.line)}</li>)}
            </ul>
          </div>
        ))}
      </div>
    </NoticeBanner>
  )
}
