import type { ReactNode } from 'react'
import BarList from '@/components/dashboard/BarList'
import BellChart from '@/components/dashboard/BellChart'
import DivergingBars from '@/components/dashboard/DivergingBars'
import DotCompare from '@/components/dashboard/DotCompare'
import { GapBars, ProgressHeat } from '@/components/dashboard/GroupedCharts'
import Heatmap from '@/components/dashboard/Heatmap'
import TileRow, { type Tile } from '@/components/dashboard/TileRow'
import NoticeBanner from '@/components/NoticeBanner'
import type { DashboardTable } from '@/data/dashboard'
import { countTrue, distinct, num, numText, pctText, pick, sum } from '@/lib/dashboardData'
import { score4 } from '@/lib/norm'

/** What goes above the numbers of one report table. `complete`: the visual itself prints every number of the table
 *  (a heatmap, a bar list with values), so the Overview may leave the plain table out; the D page always keeps it. */
export type Visual = { node: ReactNode; complete: boolean }

const scoreText = (n: number) => score4(String(n))!     // scores keep 4 digits like every table of PMS (ADR-09)

/** Campus × status grid of counts (D3). */
function statusGrid(t: DashboardTable, count: string): ReactNode {
  const statuses = distinct(t, 'Trạng thái')
  const campuses = distinct(t, 'Campus')
  const at = (org: string, status: string) => {
    const row = t.rows.find((r) => pick(t, r, 'Campus') === org && pick(t, r, 'Trạng thái') === status)
    return row ? num(pick(t, row, count)) : 0
  }
  return <Heatmap label={t.title} corner="Campus" columns={statuses} format={numText} scale={['Ít', 'Nhiều']}
    rows={campuses.map((org) => ({ key: org, label: org, values: statuses.map((s) => at(org, s)) }))} />
}

/** KPI / KRA × campus grid of average Year-End scores (D8). */
function scoreGrid(t: DashboardTable, code: string, name: string): ReactNode {
  const campuses = distinct(t, 'Campus')
  const keys = distinct(t, code)
  return <Heatmap label={t.title} corner={name} columns={campuses} format={scoreText} scale={['Điểm thấp', 'Điểm cao']}
    rows={keys.map((k) => {
      const first = t.rows.find((r) => pick(t, r, code) === k)!
      return {
        key: k, label: String(pick(t, first, name) ?? k), sub: k,
        values: campuses.map((org) => {
          const row = t.rows.find((r) => pick(t, r, code) === k && pick(t, r, 'Campus') === org)
          return row ? num(pick(t, row, 'Điểm TB')) : null
        }),
      }
    })} />
}

function tiles(label: string, items: Tile[]): ReactNode {
  return <TileRow label={label} tiles={items} />
}

/** `overview`: the Overview shows the first rows of a long ranked list only; the D page shows them all. */
export function visualOf(t: DashboardTable, overview = false): Visual | null {
  const rows = t.rows
  if (t.title === 'Phễu tiến độ') {
    return { complete: true, node: <BarList label={t.title} max={100} items={rows.map((r) => {
      const ratio = num(pick(t, r, 'Tỷ lệ (%)'))
      return { key: String(pick(t, r, 'Giai đoạn')), label: String(pick(t, r, 'Giai đoạn')), value: ratio, text: pctText(ratio),
        detail: `${pick(t, r, 'Hoàn thành')}/${pick(t, r, 'Tổng')} nhân viên` }
    })} /> }
  }
  if (t.title === 'Tiến độ theo nhóm (%)') return { complete: true, node: <ProgressHeat table={t} /> }
  if (t.title === 'Nhóm có nhân viên trễ hạn') {
    const top = overview ? rows.slice(0, 6) : rows
    const rest = rows.length - top.length
    return { complete: true, node: <><BarList label={t.title} items={top.map((r) => {
      const n = num(pick(t, r, 'Số nhân viên trễ hạn'))
      return { key: `${pick(t, r, 'Nhóm')}-${pick(t, r, 'Mã')}`, label: String(pick(t, r, 'Mã')), sub: String(pick(t, r, 'Nhóm')),
        value: n, text: `${n ?? 0} nhân viên` }
    })} />{rest > 0 && <p className="mt-3 text-xs text-muted-foreground">{`Còn ${rest} nhóm khác ở báo cáo D1.`}</p>}</> }
  }
  if (t.title === 'Ngoại lệ đánh giá') {
    return { complete: true, node: tiles(t.title, rows.map((r) => ({ label: String(pick(t, r, 'Cờ')), value: numText(num(pick(t, r, 'Số goal sheet')) ?? 0), hint: 'goal sheet' }))) }
  }
  if (t.title === 'Tổng hợp theo chức danh') {
    return { complete: false, node: tiles('Tổng của mọi chức danh', ['Đã giao', 'Đã nộp', 'Chưa có template', 'Trùng template', 'Chờ nộp lại']
      .map((c) => ({ label: c, value: numText(sum(t, c)), hint: 'goal sheet' }))) }
  }
  if (t.title === 'Trạng thái bản gốc hiện tại') {
    return { complete: true, node: tiles(t.title, rows.map((r) => ({ label: `Template ${pick(t, r, 'Trạng thái')}`, value: numText(num(pick(t, r, 'Số template')) ?? 0) }))) }
  }
  if (t.title === 'Số template theo trạng thái') return { complete: true, node: statusGrid(t, 'Số template') }
  if (t.title === 'Số yêu cầu theo trạng thái') return { complete: true, node: statusGrid(t, 'Số yêu cầu') }
  if (t.title === 'Tình trạng tự đánh giá Year-End') {
    return { complete: false, node: tiles(t.title, [
      { label: 'Nhân viên', value: numText(rows.length) },
      { label: 'Đã nộp', value: numText(countTrue(t, 'Đã nộp')), hint: `trên ${rows.length} nhân viên` },
      { label: 'Đang gia hạn', value: numText(countTrue(t, 'Đang gia hạn')) },
      { label: 'Quá hạn, tính 5B', value: numText(countTrue(t, 'Quá hạn, tính 5B')) },
    ]) }
  }
  if (t.title === 'Chênh lệch trung bình theo nhóm') return { complete: true, node: <GapBars table={t} /> }
  if (t.title === 'KPI chênh lệch nhiều nhất') {
    return { complete: false, node: <BarList label={t.title} items={rows.slice(0, 8).map((r) => {
      const gap = num(pick(t, r, 'Số mức chênh trung bình'))
      return { key: String(pick(t, r, 'Mã KPI')), label: String(pick(t, r, 'KPI')), sub: String(pick(t, r, 'Mã KPI')),
        value: gap, text: gap === null ? '—' : `${numText(gap)} mức` }
    })} /> }
  }
  if (t.title === 'Xu hướng theo L1 và campus') {
    const levels = t.columns.slice(t.columns.indexOf('Đổi mức gợi ý (%)') + 1)
    const named = (r: (typeof rows)[number]) => String(pick(t, r, 'L1') ?? pick(t, r, 'Mã L1') ?? 'Chưa có người đánh giá')
    return { complete: false, node: (
      <div className="space-y-6">
        <DotCompare label={`${t.title} · điểm trung bình`} valueLabel="Điểm TB L1 đánh giá" refLabel="Điểm TB campus"
          rows={rows.map((r) => ({ key: `${pick(t, r, 'Campus')}-${pick(t, r, 'Mã L1')}`, label: named(r),
            sub: `${pick(t, r, 'Campus')} · ${pick(t, r, 'Số nhân viên')} nhân viên`,
            value: num(pick(t, r, 'Điểm TB L1')), ref: num(pick(t, r, 'Điểm TB campus')) }))} />
        <div className="space-y-2">
          <h3 className="text-sm font-semibold">Số nhân viên ở từng mức theo L1</h3>
          <Heatmap label={`${t.title} · phân bố mức`} corner="L1" columns={levels} format={numText} scale={['Ít', 'Nhiều']}
            rows={rows.map((r) => ({ key: `${pick(t, r, 'Campus')}-${pick(t, r, 'Mã L1')}`, label: named(r), sub: String(pick(t, r, 'Campus')),
              values: levels.map((l) => num(pick(t, r, l))) }))} />
        </div>
      </div>
    ) }
  }
  if (t.title.startsWith('Phân bố ')) return { complete: false, node: <BellChart table={t} /> }
  if (t.title.startsWith('Cảnh báo lệch')) {
    if (!rows.length) return { complete: true, node: <NoticeBanner tone="info" title="Không có mức nào lệch guideline quá dung sai" /> }
    return { complete: true, node: (
      <NoticeBanner tone="warning" title={`${rows.length} mức lệch guideline quá dung sai`}>
        <ul className="space-y-0.5">
          {rows.map((r, i) => {
            const dev = num(pick(t, r, 'Lệch (điểm %)')) ?? 0
            return <li key={i}>{`${pick(t, r, 'Năm')} · ${pick(t, r, 'Giai đoạn')} · mức ${pick(t, r, 'Mức')}: lệch ${dev > 0 ? '+' : ''}${numText(dev)} điểm %, ${numText(num(pick(t, r, 'Số nhân viên lệch so với chuẩn')) ?? 0)} nhân viên`}</li>
          })}
        </ul>
      </NoticeBanner>
    ) }
  }
  if (t.title === 'Điểm KPI theo campus') return { complete: false, node: scoreGrid(t, 'Mã KPI', 'KPI') }
  if (t.title === 'Điểm KRA theo campus') return { complete: true, node: scoreGrid(t, 'Mã KRA', 'KRA') }
  if (t.title === 'Kết quả theo chu kỳ' && distinct(t, 'Mã nhân viên').length === 1 && rows.length === 1) {
    const r = rows[0]
    const score = (c: string) => { const v = pick(t, r, c); return v === null ? '—' : score4(String(v)) }
    return { complete: false, node: tiles(t.title, [
      { label: 'Final rating', value: String(pick(t, r, 'Final rating') ?? '—'), hint: `Chu kỳ ${pick(t, r, 'Năm')}` },
      { label: 'Điểm Self', value: score('Điểm Self') },
      { label: 'Điểm L1', value: score('Điểm L1') },
      { label: 'Điểm sau chuẩn hóa', value: score('Điểm sau chuẩn hóa') },
    ]) }
  }
  if (t.title === 'Điểm KRA' && distinct(t, 'Mã nhân viên').length === 1) {
    return { complete: true, node: <BarList label={t.title} items={rows.map((r) => {
      const v = num(pick(t, r, 'Điểm Year-End'))
      return { key: String(pick(t, r, 'Mã KRA')), label: String(pick(t, r, 'KRA')), sub: String(pick(t, r, 'Mã KRA')),
        value: v, text: v === null ? '—' : score4(String(pick(t, r, 'Điểm Year-End')))! }
    })} /> }
  }
  if (t.title === 'Mức áp dụng và tác động') {
    return { complete: false, node: (
      <div className="space-y-5">
        {tiles(t.title, [{ label: 'Nhân viên lên mức', value: numText(sum(t, 'Lên mức')) }, { label: 'Nhân viên xuống mức', value: numText(sum(t, 'Xuống mức')) }])}
        <DivergingBars label={`${t.title} · số nhân viên đổi mức`} downLabel="Xuống mức" upLabel="Lên mức"
          rows={rows.map((r, i) => ({ key: String(i), label: String(pick(t, r, 'Campus / nhân viên')),
            sub: `${pick(t, r, 'Campus')} · mức ${pick(t, r, 'Mức')}`,
            down: num(pick(t, r, 'Xuống mức')) ?? 0, up: num(pick(t, r, 'Lên mức')) ?? 0 }))} />
      </div>
    ) }
  }
  return null
}
