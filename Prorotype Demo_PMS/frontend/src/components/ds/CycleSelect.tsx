import HeaderSelect, { type Option } from './HeaderSelect'

type Props = { cycles: Option[]; value: string | null | undefined; onChange: (code: string) => void }

/** Cycle selector at the top right of 2.2 (Campus HR) and menu 3 (bộ lọc chủ đạo, decision 0022 B3): the box shows the
 *  cycle name ("Appraisal Year 2026"), no title outside (decision 0024 B1). The list and the chosen cycle come from the
 *  backend; an older cycle is only looked at. */
export default function CycleSelect({ cycles, value, onChange }: Props) {
  return <HeaderSelect label="Chu kỳ" options={cycles} value={value ?? ''} onChange={onChange} />
}
