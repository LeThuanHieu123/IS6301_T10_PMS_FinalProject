import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { type PolicyRow, togglePolicy } from '@/data/policies'
import { Switch } from '@/components/ui/switch'

/** Active / Inactive switch of a policy (BR-35.2, menu 8.1). Only Corporate HR gets it (allowed_actions); when a rule
 *  blocks it now (duplicate campus BR-35.3, cycles still open BR-35.8) it stays disabled and `showReason` prints why.
 *  Switching is an event in History, not a version (BR-35.9). `bare`: the switch only (the list shows the status badge). */
export default function PolicySwitch({ policy: p, showReason = false, bare = false }: { policy: PolicyRow; showReason?: boolean; bare?: boolean }) {
  const qc = useQueryClient()
  const on = p.status === 'Active'
  const action = on ? 'toggle_off' : 'toggle_on'
  const allowed = p.allowed_actions.includes(action)
  const reason = p.blocked[action]
  const flip = async (next: boolean) => {
    const { error } = await togglePolicy(p.policy_code, next)
    if (error) toast.error(errorText(error))
    else toast.success(`${p.policy_code}: ${next ? 'đã bật (Active)' : 'đã tắt (Inactive)'}`)
    qc.invalidateQueries({ queryKey: ['policies'] })
    qc.invalidateQueries({ queryKey: ['policy', p.policy_code] })
    qc.invalidateQueries({ queryKey: ['policy-history', p.policy_code] })
  }
  return (
    <div className="space-y-1">
      <label className={`flex items-center gap-2 text-sm ${bare ? 'justify-center' : ''}`} title={reason}>
        <Switch checked={on} disabled={!allowed} onCheckedChange={flip} aria-label={`Bật / tắt ${p.policy_code}`}
          aria-describedby={reason && showReason ? `${p.policy_code}-why` : undefined} />
        {!bare && <span className={on ? '' : 'text-muted-foreground'}>{p.status}</span>}
      </label>
      {reason && showReason && <p id={`${p.policy_code}-why`} className="max-w-md text-xs text-muted-foreground">{reason}</p>}
    </div>
  )
}
