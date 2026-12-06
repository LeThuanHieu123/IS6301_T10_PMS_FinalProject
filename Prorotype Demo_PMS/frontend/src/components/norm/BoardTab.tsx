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

/** Levels the screen warns about (backend `alert`: Final (Post Norm) off the guideline while the campus is not published,
 *  BR-27.1, CR-034 B1, B3): the lines of the warning bar and the icon of the tab. */
export const offRows = (rows: LevelRow[]) => rows.filter((r) => r.alert)

/** "2B: Ideal 2 nhân viên (12%) · Actual 9 nhân viên (47,4%) · Final 9 nhân viên (47,4%)" (decision 0035 B10: whole people). */
const warnLine = (r: LevelRow) => `${r.level_code}: Ideal ${r.expected_people} nhân viên (${shareText(r.standard_share)}) · `
  + `Actual ${r.count} nhân viên (${shareText(r.share)}) · Final ${r.post_count} nhân viên (${shareText(r.post_share)})`

/** Tab "Bảng chuẩn hóa" of menu 4 (brief INC-08 màn hình 1; CR-033, decision 0035 B9, B10; CR-034, decision 0036 B1, B3):
 *  first, right under the tabs, the bar of the levels whose Final is off the guideline (open at first, X closes it,
 *  pressing the tab opens it again; none once the campus is published), then the number cards, the bell curve, the 10
 *  level cards and the people table. Pressing a level card filters the table. Everything shown comes from the backend. */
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
