import type { Board } from '@/data/normalization'
import { pctText, score4 } from '@/lib/norm'
import StatCard from '@/components/ds/StatCard'

/** Number cards of the Calibration Board (brief INC-08 màn hình 1; sample UI: Head Count, Normalized For, Recommended):
 *  people in the pool, suggested level with the two means, level applied to the pool, Recommended and Normalized for.
 *  Every number comes from the backend. */
export default function PoolStats({ b }: { b: Board }) {
  const extra = [b.waiting.length ? `đang chờ L1: ${b.waiting.length}` : null, b.missing.length ? `thiếu L1 rating: ${b.missing.length}` : null]
    .filter(Boolean).join(' · ')
  const pct = (n: number) => (b.people ? `${Math.round((n / b.people) * 100)}%` : '—')
  return (
    <div className="grid grid-cols-2 gap-3 lg:grid-cols-5">
      <StatCard label="Số người trong pool" value={b.people} hint={extra || `${b.org_name}`} />
      <StatCard label="Mức gợi ý" value={pctText(b.suggested_pct) ?? '—'}
        hint={b.suggested_pct === null
          ? (b.people ? `Pool dưới ${b.min_pool_size} người: không có gợi ý` : 'Pool chưa có người')
          : `Điểm TB pool ${score4(b.pool_mean)} · bell curve chuẩn ${Number(b.ideal_mean).toFixed(2)}`} />
      <StatCard label="Mức đang áp cho pool" value={pctText(b.pool_level?.pct) ?? '—'}
        hint={b.pool_level ? `Vòng ${b.pool_level.round_no} · ${b.pool_level.status}` : 'Chưa áp mức'} />
      <StatCard label="Recommended" value={`${b.recommended}/${b.people}`} hint={`${pct(b.recommended)} số người có mức gợi ý khác 0`} />
      <StatCard label="Normalized for" value={`${b.normalized_for}/${b.people}`} hint={`${pct(b.normalized_for)} số người có mức áp khác 0`} />
    </div>
  )
}
