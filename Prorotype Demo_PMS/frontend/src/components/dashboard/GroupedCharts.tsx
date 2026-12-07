import { useState } from 'react'
import BarList from '@/components/dashboard/BarList'
import GroupSwitch from '@/components/dashboard/GroupSwitch'
import Heatmap from '@/components/dashboard/Heatmap'
import type { DashboardTable } from '@/data/dashboard'
import { distinct, num, numText, pctText, pick } from '@/lib/dashboardData'

const NO_RATER = 'Chưa có người đánh giá'

function useGroup(table: DashboardTable) {
  const groups = distinct(table, 'Nhóm')
  const [chosen, setChosen] = useState(groups[0] ?? '')
  const group = groups.includes(chosen) ? chosen : groups[0] ?? ''
  const rows = table.rows.filter((r) => pick(table, r, 'Nhóm') === group)
  return { groups, group, setGroup: setChosen, rows }
}

/** D1 "Tiến độ theo nhóm (%)": one row per campus / phòng ban / L1 of the chosen group, one column per step (8 steps of the
 *  backend, in its order), cell = % done. */
export function ProgressHeat({ table }: { table: DashboardTable }) {
  const { groups, group, setGroup, rows } = useGroup(table)
  const steps = table.columns.slice(table.columns.indexOf('Số nhân viên') + 1)
  return (
    <div className="space-y-4">
      <GroupSwitch label="Nhóm trên biểu đồ tiến độ" groups={groups} value={group} onChange={setGroup} />
      <Heatmap label={`${table.title} · ${group}`} corner={group} columns={steps} max={100} format={(n) => pctText(n)}
        scale={['0%', '100%']}
        rows={rows.map((r) => ({
          key: String(pick(table, r, 'Mã') ?? NO_RATER), label: String(pick(table, r, 'Mã') ?? NO_RATER),
          sub: `${numText(num(pick(table, r, 'Số nhân viên')) ?? 0)} nhân viên`,
          values: steps.map((s) => num(pick(table, r, s))),
        }))} />
    </div>
  )
}

/** D5 "Chênh lệch trung bình theo nhóm": average gap in levels between self and L1 rating, one bar per campus / phòng ban / L1. */
export function GapBars({ table }: { table: DashboardTable }) {
  const { groups, group, setGroup, rows } = useGroup(table)
  return (
    <div className="space-y-4">
      <GroupSwitch label="Nhóm trên biểu đồ chênh lệch" groups={groups} value={group} onChange={setGroup} />
      <BarList label={`${table.title} · ${group}`}
        items={rows.map((r) => {
          const gap = num(pick(table, r, 'Số mức chênh trung bình'))
          return {
            key: String(pick(table, r, 'Mã') ?? NO_RATER), label: String(pick(table, r, 'Mã') ?? NO_RATER),
            value: gap, text: gap === null ? '—' : `${numText(gap)} mức`,
            detail: `${numText(num(pick(table, r, 'Số nhân viên')) ?? 0)} nhân viên`,
          }
        }).sort((a, b) => (b.value ?? 0) - (a.value ?? 0))} />
    </div>
  )
}
