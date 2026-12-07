import { SEGMENT_TRACK, segmentItem } from '@/lib/segmented'

type Props = { label: string; groups: string[]; value: string; onChange: (group: string) => void }

/** Campus / Phòng ban / L1 above a chart of D1 and D5: the segmented switch of the system (lib/segmented.ts), one button per
 *  group the backend sent. Hidden when there is only one group. */
export default function GroupSwitch({ label, groups, value, onChange }: Props) {
  if (groups.length < 2) return null
  return (
    <div role="group" aria-label={label} className={SEGMENT_TRACK}>
      {groups.map((g) => (
        <button key={g} type="button" aria-pressed={g === value} className={segmentItem(g === value)} onClick={() => onChange(g)}>{g}</button>
      ))}
    </div>
  )
}
