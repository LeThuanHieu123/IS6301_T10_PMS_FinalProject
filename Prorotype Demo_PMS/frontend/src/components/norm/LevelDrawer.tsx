import { useEffect, useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText, fieldErrors } from '@/data/api'
import { type Board, type Member, type Preview, applyPerson, applyPool, previewLevels } from '@/data/normalization'
import { LEVEL_CODES, codeOfPct, pctText, score4, shareText } from '@/lib/norm'
import CountedTextarea from '@/components/ds/CountedTextarea'
import FieldList from '@/components/ds/FieldList'
import FormDrawer, { FormActions } from '@/components/ds/FormDrawer'
import FormField from '@/components/ds/FormField'
import { Button } from '@/components/ui/button'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'

export type LevelOpen = { kind: 'pool' } | { kind: 'person'; member: Member; preset: string | null } | null
type Props = { b: Board; open: LevelOpen; onClose: () => void; onPreview: (p: Preview | null) => void }

const NAME: Record<string, string> = {
  'NL-M15': 'Scale Down 15%', 'NL-M10': 'Scale Down 10%', 'NL-M05': 'Scale Down 5%', 'NL-000': 'No Change',
  'NL-P05': 'Scale Up 5%', 'NL-P10': 'Scale Up 10%', 'NL-P15': 'Scale Up 15%',
}

/** Áp mức (PM-33, BR-23, BR-24.2, BR-28.1): one of the 7 levels for the campus or for one person, a reason (≤ 500,
 *  required), and the preview of the result before saving (POST …/preview: nothing is written; the bell curve of the page
 *  shows the preview while the drawer is open). Saving runs choose_level / redo and the Re-Calculate at once in the backend.
 *  For one person the level applied and the preview say "tính từ điểm gốc 4.2000": every round starts again from the
 *  score before normalization, never stacked (BR-23.1; CR-033, decision 0035 B3). */
export default function LevelDrawer({ b, open, onClose, onPreview }: Props) {
  const qc = useQueryClient()
  const person = open?.kind === 'person' ? open.member : null
  const start = open?.kind === 'person' ? (open.preset ?? codeOfPct(open.member.own_pct ?? open.member.pct) ?? b.pool_level?.level_code ?? 'NL-000')
    : (b.pool_level?.level_code ?? b.suggested_code ?? 'NL-000')
  const [code, setCode] = useState(start)
  const [reason, setReason] = useState('')
  const [errors, setErrors] = useState<Record<string, string>>({})
  const [preview, setPreview] = useState<Preview | null>(null)
  const [busy, setBusy] = useState(false)
  useEffect(() => { if (open) { setCode(start); setReason(''); setErrors({}) } }, [open]) // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!open) { setPreview(null); onPreview(null); return }
    let live = true
    previewLevels(b.cycle_id, person ? null : code, person ? { [person.emp_code]: code } : null)
      .then((p) => { if (live) { setPreview(p); onPreview(p) } }).catch(() => undefined)
    return () => { live = false }
  }, [open, code]) // eslint-disable-line react-hooks/exhaustive-deps
  const mine = person && preview?.members.find((m) => m.emp_code === person.emp_code)
  const warns = (preview?.distribution ?? []).filter((r) => r.post_warn)
  const save = async () => {
    setBusy(true)
    const { error } = person ? await applyPerson(person.goal_sheet_id, code, reason, b.revision) : await applyPool(b.cycle_id, code, reason, b.revision)
    setBusy(false)
    if (error) {
      setErrors(fieldErrors(error)); toast.error(errorText(error))
      if ((error as { code?: string }).code === 'DR-05') await qc.invalidateQueries({ queryKey: ['board'] })    // reload the board
      return
    }
    await Promise.all(['board', 'pools', 'norm-records'].map((k) => qc.invalidateQueries({ queryKey: [k] })))
    toast.success(person ? `Đã áp ${pctText(String(LEVEL_CODES.indexOf(code) * 0.05 - 0.15))} cho ${person.full_name}`
      : `Đã áp ${NAME[code]} cho campus ${b.org_code}`)
    onClose()
  }
  const options = LEVEL_CODES.map((c) => ({ c, text: `${NAME[c]}${c === b.suggested_code && !person ? ' (gợi ý)' : ''}` }))
  return (
    <FormDrawer open={!!open} onClose={onClose} title={person ? `Chỉnh mức riêng: ${person.full_name}` : `Áp mức cho campus ${b.org_code}`}
      description={person ? 'Mức riêng thay cho mức của campus (BR-23.2). Luôn tính từ điểm trước chuẩn hóa.'
        : 'Áp cho mọi người trong campus chưa có mức riêng. Luôn tính từ điểm trước chuẩn hóa, không cộng dồn.'}>
      <div className="space-y-5">
        {person && <FieldList rows={[
          ['Điểm gốc (Year-End trước chuẩn hóa)', `${score4(person.pre_norm_score)} (${person.pre_norm_level})`],
          ['Mức campus đang áp', pctText(b.pool_level?.pct) ?? '—'],
          ['Mức đang áp cho người này', person.pct === null ? '—'
            : `${pctText(person.pct)} (${person.own_pct !== null ? 'riêng' : 'theo campus'}), tính từ điểm gốc ${score4(person.pre_norm_score)}`]]} />}
        <FormField id="nl-level" label="Mức chuẩn hóa" required error={errors.level_code}>
          <Select value={code} onValueChange={setCode}>
            <SelectTrigger id="nl-level" aria-label="Mức chuẩn hóa"><SelectValue /></SelectTrigger>
            <SelectContent>{options.map((o) => <SelectItem key={o.c} value={o.c}>{o.text}</SelectItem>)}</SelectContent>
          </Select>
        </FormField>
        <FormField id="nl-reason" label="Lý do" required error={errors.reason}>
          <CountedTextarea id="nl-reason" rows={3} max={500} value={reason} onChange={(e) => setReason(e.target.value)}
            aria-invalid={!!errors.reason} aria-describedby="nl-reason-msg" />
        </FormField>
        <section aria-label="Xem trước" className="space-y-2 rounded-xl border p-5">
          <h3 className="text-sm font-semibold">Xem trước (chưa lưu)</h3>
          {!preview && <p className="text-sm text-muted-foreground">Đang tính…</p>}
          {preview && mine && <p className="text-sm">Điểm sau <b className="tabular-nums">{score4(mine.post_score) ?? '—'}</b> · Normalized Rating <b>{mine.post_level ?? '—'}</b>{mine.changed ? ' (đổi rating)' : ''}</p>}
          {preview && mine && <p className="text-sm text-muted-foreground">Tính từ điểm gốc {score4(person?.pre_norm_score)}, không cộng dồn các vòng trước.</p>}
          {preview && !person && <p className="text-sm">{preview.changed_count} / {b.people} người đổi rating.</p>}
          {preview && (warns.length
            ? <ul className="space-y-0.5 text-sm text-muted-foreground">{warns.map((r) => (
                <li key={r.level_code}>Lệch {r.level_code}: {r.post_count} người ({shareText(r.post_share)}), chuẩn {shareText(r.standard_share)} ± {shareText(r.tolerance)} ({r.expected_people} người)</li>))}</ul>
            : <p className="text-sm text-muted-foreground">Sau chuẩn hóa không mức nào lệch guideline.</p>)}
        </section>
      </div>
      <FormActions>
        <Button variant="outline" onClick={onClose}>Hủy</Button>
        <Button disabled={busy} onClick={save}>Áp mức</Button>
      </FormActions>
    </FormDrawer>
  )
}
