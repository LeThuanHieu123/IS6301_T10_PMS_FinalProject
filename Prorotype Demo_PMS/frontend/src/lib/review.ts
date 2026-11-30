// Small pure helpers of the Mid-Year review screens (menu 5, 6, tab Mid-Year of menu 3). Numbers and rules stay in the
// backend; this only orders what it sent and words what is hidden.
import type { MidYear, MyKpi, MyKra, Side } from '@/data/midyear'
import { phaseOf, yeOf } from '@/data/yearend'
import { fmt } from '@/lib/format'
import { fmtAt } from '@/lib/stamps'

export type FlatKpi = { kra: MyKra; kpi: MyKpi }

/** Every KPI in the order of the screen (KRA, then KPI): the order of "Trước" / "Sau" in the drawer. */
export const flatKpis = (b: MidYear): FlatKpi[] => b.kras.flatMap((kra) => kra.kpis.map((kpi) => ({ kra, kpi })))

/** What the employee reads where the L1's part is not shown yet at Mid-Year (BR-36.7, CR-026): "L1 chưa đánh giá". Year-End
 *  keeps "Hiện sau khi công bố" (INC-7). */
export const L1_NOT_YET = 'L1 chưa đánh giá'
/** Year-End: the employee sees nothing of the L1 before the results are published (BR-36.1, BR-36.7). */
export const AFTER_PUBLISH = 'Hiện sau khi công bố'

/** What stands where a side is not shown yet (BR-36.7, BR-46.4): the employee's L1 part waits for the L1's Submit. */
export function hiddenText(b: MidYear, side: Side): string {
  const round = phaseOf(b) === 'YE' ? 'Year-End' : 'Mid-Year'
  if (side === 'L1') return b.viewer === 'EMP' ? (round === 'Year-End' ? AFTER_PUBLISH : L1_NOT_YET) : `L1 chưa Submit đánh giá ${round}`
  return `Nhân viên chưa Submit tự đánh giá ${round}`
}

/** The same in a table cell, short. */
export const hiddenShort = (b: MidYear, side: Side) => (side === 'L1' && b.viewer === 'EMP'
  ? (phaseOf(b) === 'YE' ? AFTER_PUBLISH : L1_NOT_YET) : 'Chưa Submit')

/** The chip text of a level: "3A". */
export const sideLevel = (k: MyKpi, side: Side) => (side === 'Employee' ? k.self?.level : k.l1?.level) ?? null

/** KPI of a KRA with a level of this side: "x / y" of the KRA table; null when the side is not shown to the reader. */
export function doneOf(kra: MyKra, side: Side): number | null {
  const shown = kra.kpis.some((k) => (side === 'Employee' ? k.self : k.l1) !== null)
  return shown ? kra.kpis.filter((k) => sideLevel(k, side)).length : null
}

/** The message of a refused Submit for one KPI as a short word for its row (BR-19.1, DR-18). */
export const errorWord = (message: string) => (message.includes('DR-18') ? 'Cần nhận xét' : 'Thiếu mức')

/** "Đã Submit 12/07/2026" or "Nháp": the state of a side shown next to the name of its block (CR-026 mục F). */
export function sideState(b: MidYear, side: Side): string {
  const at = (side === 'Employee' ? b.self_side : b.l1_side).submitted_at
  return at ? `Đã Submit ${fmtAt(at).slice(0, 10)}` : 'Nháp'
}

/** The three deadline lines of the notice bar "Hạn đánh giá Mid-Year" (CR-026 mục G). The dates come from the backend
 *  (`dates`); this only words them. */
export function deadlineLines(b: MidYear): string[] {
  const d = (iso: string) => fmtAt(iso)
  const ye = yeOf(b)
  if (ye && b.viewer === 'L1') {                     // Year-End, the person rating (INC-7b): 30/11 reminds, 15/12 locks (BR-44.1)
    return [`L1 đánh giá: trước ${fmt(ye.l1_due)} (hạn để nhắc)`, `Submit được tới hết ${fmt(ye.l1_last)}`,
      `Quá hạn tối đa mà chưa Submit: goal sheet thiếu L1 rating, không vào chuẩn hóa (BR-44.3)`]
  }
  if (ye) {                                          // Year-End (INC-7a): the person's own due date, extended or not (BR-34.1)
    return [`Tự đánh giá: Submit được tới hết ${fmt(ye.self_due)}${ye.extended ? ` (đã gia hạn từ ${fmt(ye.base_due)})` : ''}`,
      `L1 đánh giá: trước ${fmt(b.dates.l1_due)}`,
      `Quá hạn mà chưa Submit: phần tự đánh giá tính 5B (BR-34.2)`]
  }
  return [`Tự đánh giá: trước ${d(b.dates.self_due)} (hạn để nhắc)`, `L1 đánh giá: trước ${d(b.dates.l1_due)} (hạn để nhắc)`,
    `Submit được tới hết ${d(b.dates.close)}`]
}

/** Whether the line the backend writes above the block is the one about the deadlines (window open, goal sheet submitted):
 *  then the bar of the three deadlines shows in its place. The backend says which kind of line it is (`banner_kind`); the
 *  other kinds (not open, goal first, closed, exception) stay a plain line until the last clean-up (PROGRESS). */
export const isDeadlineBanner = (b: MidYear) => b.banner_kind === 'deadlines'
