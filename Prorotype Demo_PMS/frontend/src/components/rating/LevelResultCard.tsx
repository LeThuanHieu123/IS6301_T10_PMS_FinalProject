import type { ReactNode } from 'react'
import { Info } from 'lucide-react'
import type { LevelResult } from '@/data/levelResult'

type Props = {
  r: LevelResult
  title: string                      // "Mức tổng Mid-Year"
  note?: string                      // "Chỉ để tham khảo, không tính vào final rating"
  waiting?: string                   // the line while the level of both sides is not there yet
  sides?: boolean                    // false: no line with each side (Year-End: the total cards above say it, CR-031)
  children?: ReactNode               // more inside the block, at its end (Year-End: "Xem chi tiết chuẩn hóa", CR-031)
}

/** "30" / "33.5": a weight of the policy as the backend keeps it (Numeric 5,2). */
const w = (v: number) => String(Number(v.toFixed(2)))

/** The levels of the two sides and the Self : L1 ratio, each part only when the backend sent it (C3 of decision 0032:
 *  a side the viewer may not see yet is left out). Parts of one result, so "·" may join them (standard section 4). */
function SidesLine({ r }: { r: LevelResult }) {
  const parts = [
    r.self_level && <>Tự đánh giá <b className="font-bold text-tertiary">{r.self_level}</b></>,
    r.l1_level && <>L1 đánh giá <b className="font-bold text-tertiary">{r.l1_level}</b></>,
    r.self_weight !== null && r.l1_weight !== null && <>Tỷ lệ {w(r.self_weight)} : {w(r.l1_weight)}</>,
  ].filter(Boolean)
  if (!parts.length) return null
  return (
    <p className="flex flex-wrap items-center justify-center gap-x-2 gap-y-1 text-sm text-foreground">
      {parts.map((p, i) => <span key={i} className="inline-flex items-center gap-2">{i > 0 && <span aria-hidden>·</span>}<span>{p}</span></span>)}
    </p>
  )
}

/** The result block under the KRA table (decision 0032, CR-029; idea of the sample "Final Rating" mapped onto our standard).
 *  Round 3 (decision 0032 F, E1 again): the light block of the first version, only stronger. A solid Indigo frame (2 px) on
 *  an Indigo tint (10 %, twice the first version, still a light ground), the title bold Indigo, the level of both sides big
 *  in Indigo (36 px) with the Vietnamese name of the scale ("Đạt kỳ vọng") on a white chip with an Indigo frame, a line
 *  with each side and the ratio in the text colour, and the note in Indigo (every text ≥ 4.5 : 1 on the tint). Without the
 *  level of both sides it reads `waiting` and keeps only the sides shown. Levels and names come from the backend; nothing
 *  is computed here. Shared by Mid-Year and Year-End (CR-030; the final rating of CR-031 with `sides={false}` and its
 *  normalization details as `children`). */
export default function LevelResultCard({ r, title, note, waiting = 'Có kết quả khi cả hai bên đã Submit', sides = true, children }: Props) {
  return (
    <section aria-label={title} className="space-y-3 rounded-xl border-2 border-tertiary bg-tertiary/10 px-5 py-6 text-center">
      <h4 className="text-base font-bold text-tertiary">{title}</h4>
      {r.level ? (
        <p className="flex flex-wrap items-center justify-center gap-3">
          <span className="text-4xl leading-10 font-bold text-tertiary tabular-nums">{r.level}</span>
          {r.label && <span className="inline-flex h-8 items-center rounded-full border-[1.5px] border-tertiary bg-card px-3.5 text-sm font-semibold text-tertiary">{r.label}</span>}
        </p>
      ) : (
        <p className="text-value font-semibold text-foreground">{waiting}</p>
      )}
      {sides && <SidesLine r={r} />}
      {note && <p className="flex items-center justify-center gap-1.5 text-sm text-tertiary"><Info aria-hidden className="size-4 shrink-0" />{note}</p>}
      {children}
    </section>
  )
}
