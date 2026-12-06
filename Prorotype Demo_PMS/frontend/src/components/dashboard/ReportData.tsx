import { useState } from 'react'
import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Link } from 'react-router'
import DashboardSelect from '@/components/dashboard/DashboardSelect'
import DataTable from '@/components/ds/DataTable'
import ListPanel from '@/components/ds/ListPanel'
import StatusBadge from '@/components/StatusBadge'
import NoticeBanner from '@/components/NoticeBanner'
import type { DashboardTable } from '@/data/dashboard'
import { LINE, score4 } from '@/lib/norm'

const number = new Intl.NumberFormat('vi-VN', { maximumFractionDigits: 2 })

export function cellText(value: DashboardTable['rows'][number][number]): string {
  if (value === null) return '—'
  if (typeof value === 'boolean') return value ? 'Có' : 'Không'
  if (typeof value === 'number' || /^-?\d+\.\d+$/.test(value)) return number.format(Number(value))
  if (/^-?\d+(\.\d+)?%$/.test(value)) return `${number.format(Number(value.slice(0, -1)))}%`
  if (/^\d{4}-\d\d-\d\d$/.test(value)) return value.split('-').reverse().join('/')
  return value
}

function Distribution({ table }: { table: DashboardTable }) {
  const data = table.rows.slice().reverse().map(([level, ideal, , before, , after]) => ({
    level, ideal: Number(ideal), before: Number(before), after: after === null ? null : Number(after),
  }))
  return (
    <div className="mb-4 h-64 min-w-0" aria-label={table.title}>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 8, right: 20, left: 0, bottom: 0 }}>
          <CartesianGrid stroke="var(--border)" strokeDasharray="3 3" />
          <XAxis dataKey="level" />
          <YAxis unit="%" width={48} />
          <Tooltip formatter={(value) => `${number.format(Number(value))}%`} />
          <Legend />
          <Line name={LINE.ideal} dataKey="ideal" stroke="var(--chart-1)" strokeWidth={2} isAnimationActive={false} />
          <Line name={LINE.actual} dataKey="before" stroke="var(--chart-2)" strokeWidth={2} isAnimationActive={false} />
          {data.some((r) => r.after !== null) && (
            <Line name={LINE.final} dataKey="after" stroke="var(--chart-3)" strokeWidth={2} strokeDasharray="6 3" isAnimationActive={false} />
          )}
        </LineChart>
      </ResponsiveContainer>
    </div>
  )
}

function ProgressChart({ table }: { table: DashboardTable }) {
  const data = table.rows.map(([label, , , ratio]) => ({ label, ratio: Number(ratio) }))
  return (
    <div className="mb-4 h-72">
      <ResponsiveContainer>
        <BarChart data={data} layout="vertical" margin={{ right: 18, left: 10 }}>
          <XAxis type="number" domain={[0, 100]} unit="%" />
          <YAxis type="category" dataKey="label" width={170} tick={{ fontSize: 12 }} />
          <Tooltip formatter={(value) => `${number.format(Number(value))}%`} />
          <Bar name="Hoàn thành" dataKey="ratio" fill="var(--chart-2)" radius={4} isAnimationActive={false} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

function GroupProgress({ table }: { table: DashboardTable }) {
  const groups = [...new Set(table.rows.map((row) => String(row[0])))]
  const [selection, setSelection] = useState('Campus')
  const group = groups.includes(selection) ? selection : groups[0]
  const rows = table.rows.filter((r) => r[0] === group).map((r) => ({
    name: r[1] ?? 'Chưa có người đánh giá', goal: Number(r[4]), self: Number(r[7]), manager: Number(r[8]),
  }))
  if (!rows.length) return null
  return (
    <div className="space-y-3">
      {groups.length > 1 && (
        <div className="max-w-52">
          <DashboardSelect label="Nhóm trên biểu đồ" selected={group}
            options={groups.map((value) => ({ value, label: value }))} onChange={setSelection} />
        </div>
      )}
      <div className="max-h-80 overflow-y-auto">
        <div style={{ height: Math.max(180, rows.length * 65 + 48) }}>
          <ResponsiveContainer>
            <BarChart data={rows} layout="vertical" margin={{ right: 18, left: 0 }}>
              <XAxis type="number" domain={[0, 100]} unit="%" />
              <YAxis type="category" dataKey="name" width={92} tick={{ fontSize: 12 }} />
              <Tooltip formatter={(value) => `${number.format(Number(value))}%`} />
              <Legend />
              <Bar name="Nộp mục tiêu" dataKey="goal" fill="var(--chart-1)" isAnimationActive={false} />
              <Bar name="Tự đánh giá Year-End" dataKey="self" fill="var(--chart-2)" isAnimationActive={false} />
              <Bar name="L1 đánh giá Year-End" dataKey="manager" fill="var(--chart-3)" isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  )
}

export default function ReportData({ table, href }: { table: DashboardTable; href?: string }) {
  const rows = table.rows.map((values, index) => ({ values, index }))
  const columns = table.columns.map((label, index) => ({
    key: String(index), header: label, width: '8rem', wrap: ['Ghi chú', 'Lý do', 'Nhân viên'].includes(label),
    cell: (row: (typeof rows)[number]) => {
      const value = row.values[index] ?? null
      return (label === 'Trạng thái' || label === 'Chu kỳ') && typeof value === 'string'
        ? <StatusBadge status={value} />
        : label.startsWith('Điểm ') && (typeof value === 'number' || typeof value === 'string')
          ? <span className="tabular-nums" title={String(value)}>{score4(String(value))}</span>
          : cellText(value)
    },
  }))
  return (
    <section className="min-w-0 space-y-3 rounded-xl border bg-card p-4 shadow-xs sm:p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-base font-semibold">{table.title}</h2>
        {href && <Link to={href} className="text-sm font-medium text-primary hover:underline"
          aria-label={`Mở báo cáo · ${table.title}`}>Mở báo cáo</Link>}
      </div>
      {table.title.startsWith('Phân bố ') && <Distribution table={table} />}
      {table.title === 'Phễu tiến độ' && <ProgressChart table={table} />}
      {table.title === 'Tiến độ theo nhóm (%)' && <GroupProgress table={table} />}
      {table.title.startsWith('Cảnh báo lệch') && rows.length > 0 && (
        <NoticeBanner tone="warning" title="Có mức vượt dung sai guideline" />
      )}
      <ListPanel>
        <DataTable label={table.title} rows={rows} columns={columns} rowKey={(r) => String(r.index)} />
      </ListPanel>
    </section>
  )
}
