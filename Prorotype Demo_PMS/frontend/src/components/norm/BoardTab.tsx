import { useState } from 'react'
import type { Board, LevelRow, Member } from '@/data/normalization'
import { shareText } from '@/lib/norm'
import BellCurve from '@/components/norm/BellCurve'
import LevelCards from '@/components/norm/LevelCards'
import MemberTable from '@/components/norm/MemberTable'
import PoolStats from '@/components/norm/PoolStats'
import NoticeBanner from '@/components/NoticeBanner'

type Props = {
  b: Board; rows: LevelRow[]; preview: boolean
  warnOpen: boolean; onWarnClose: () => void
  applied: string; onApplied: (v: string) => void          // people table filter "Áp mức" (the confirm box of Publish sets it)
  onPool: () => void; onPerson: (m: Member, code: string | null) => void; onOpen: (m: Member) => void
}

/** Levels off the guideline, before or after (BR-27.1): the lines of the warning bar and the count in the tab. */
export const offRows = (rows: LevelRow[]) => rows.filter((r) => r.warn || r.post_warn)

/** "2B: Ideal 2 người (12%) · Actual 9 người (47,4%) · Final 9 người (47,4%)" (decision 0035 B10: whole people). */
const warnLine = (r: LevelRow) => `${r.level_code}: Ideal ${r.expected_people} người (${shareText(r.standard_share)}) · `
  + `Actual ${r.count} người (${shareText(r.share)}) · Final ${r.post_count} người (${shareText(r.post_share)})`

/** Tab "Bảng chuẩn hóa" of menu 4 (brief INC-08 màn hình 1; CR-033, decision 0035 B9, B10): first, right under the tabs, the
 *  bar of the levels off the guideline (open at first, X closes it, the warning icon of the tab opens it again; read only
 *  after publish, C3), then the number cards, the bell curve, the 10 level cards and the people table. Pressing a level
 *  card filters the table. Everything shown comes from the backend. */
export default function BoardTab({ b, rows, preview, warnOpen, onWarnClose, applied, onApplied, onPool, onPerson, onOpen }: Props) {
  const [level, setLevel] = useState('')
  const warns = offRows(rows)
  return (
    <div className="space-y-5">
      {warns.length > 0 && warnOpen && (
        <NoticeBanner tone="warning" title={`${warns.length} mức lệch guideline (chỉ cảnh báo, không chặn publish)`} onClose={onWarnClose}>
          {warns.map((r) => <p key={r.level_code} className="tabular-nums">{warnLine(r)}</p>)}
        </NoticeBanner>
      )}
      <PoolStats b={b} />
      <BellCurve rows={rows} preview={preview} published={b.cycle_status !== 'Normalization'} />
      <LevelCards rows={rows} value={level} onChange={setLevel} />
      <div id="nl-members" className="scroll-mt-4">
        <MemberTable b={b} level={level} applied={applied} onApplied={onApplied} onPool={onPool} onPerson={onPerson} onOpen={onOpen} />
      </div>
    </div>
  )
}
