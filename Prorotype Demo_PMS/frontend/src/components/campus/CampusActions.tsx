import { useState } from 'react'
import { useNavigate } from 'react-router'
import { CheckCheck, GitCompareArrows, PencilLine } from 'lucide-react'
import { toast } from 'sonner'
import { fmt } from '@/lib/format'
import { errorText } from '@/data/api'
import { type ApplyMode, type ApplyOut, applyCampus, withdrawRequest } from '@/data/campus'
import type { Template } from '@/data/templates'
import { useTemplateWrite } from '@/data/useTemplateWrite'
import AssignNote from '@/components/campus/AssignNote'
import ConfirmBox from '@/components/ds/ConfirmBox'
import ProposalDrawer from '@/components/campus/ProposalDrawer'
import { requestLink } from '@/components/campus/RequestTable'
import VersionDrawer from '@/components/campus/VersionDrawer'
import RowActions from '@/components/ds/RowActions'
import ResubmitNote from '@/components/campus/ResubmitNote'
import { Button } from '@/components/ui/button'

type Open = 'apply' | 'withdraw' | 'propose' | 'version' | null

const TITLE: Record<ApplyMode, string> = { follow: 'Apply', approved: 'Apply bản đã duyệt', original: 'Apply nguyên bản gốc' }

/** Header buttons of a template for the Campus HR (bản campus of his campus in the chosen cycle), from the backend's
 *  allowed_actions. Apply = Apply Template Library to Employee (decision 0022 B1): the system then gives goals across the
 *  campus. "Xem thay đổi v2" when a new bản gốc waits for Theo / Giữ, else "Apply" (status New: theo hết, or the version
 *  carried from the cycle before) or "Apply bản đã duyệt" (status Approved); "Đề xuất thay đổi" (shown off with its
 *  reason when a rule blocks it, e.g. the lock date BR-39.6); ⋮ Apply nguyên bản gốc (BR-40.6), Withdraw (BR-41.3),
 *  Xem yêu cầu đang chờ. */
export default function CampusActions({ t }: { t: Template }) {
  const c = t.campus!
  const navigate = useNavigate()
  const write = useTemplateWrite()
  const [open, setOpen] = useState<Open>(null)
  const can = (a: string) => c.allowed_actions.includes(a)
  const close = () => setOpen(null)
  const done = (r: { error?: unknown }) => { if (!r.error) close() }
  const [check, setCheck] = useState<{ mode: ApplyMode; out: ApplyOut } | null>(null)
  const ask = async (mode: ApplyMode) => {             // the backend works out what the Apply does, nothing saved (BR-39.5)
    const r = await applyCampus(t.template_code, c.org_code, mode, c.revision, true)
    if (r.error) toast.error(errorText(r.error))
    else if (r.data) { setCheck({ mode, out: r.data }); setOpen('apply') }
  }
  const mode = check?.mode ?? 'follow'
  const what = mode === 'original' ? `nguyên bản gốc v${c.latest_version}; phần riêng của ${c.org_code} (${c.part.length} mục) thôi hiệu lực, lịch sử vẫn giữ (BR-40.6)`
    : mode === 'approved' ? `bản đã duyệt ${c.approved_request ?? ''} (BR-39.2)`
    : c.carried && !c.has_current && c.base_version === c.latest_version ? `bản mang sang từ chu kỳ trước (${c.carried}), không cần duyệt (BR-40.7)`
    : `theo bản gốc v${c.latest_version}, không cần duyệt; phần riêng đã duyệt mà version mới không đụng tới vẫn giữ (BR-40.4)`
  return (
    <>
      {(can('propose') || !!c.blocked.propose) && (
        <Button disabled={!can('propose')} title={c.blocked.propose} onClick={() => setOpen('propose')}>
          <PencilLine className="size-4" />Đề xuất thay đổi
        </Button>
      )}
      {can('version')
        ? <Button onClick={() => setOpen('version')}><GitCompareArrows className="size-4" />Xem thay đổi v{c.latest_version}</Button>
        : can('apply_approved') ? <Button onClick={() => ask('approved')}><CheckCheck className="size-4" />Apply bản đã duyệt</Button>
        : can('apply') && <Button onClick={() => ask('follow')}><CheckCheck className="size-4" />Apply</Button>}
      <RowActions label={`${t.template_code} ${c.org_code}`} actions={[
        ...(can('apply_original') ? [{ key: 'original', label: 'Apply nguyên bản gốc', onClick: () => ask('original') }] : []),
        ...(c.pending_request ? [{ key: 'req', label: 'Xem yêu cầu đang chờ', onClick: () => navigate(requestLink(c.pending_request!)) }] : []),
        ...(c.approved_request ? [{ key: 'ok', label: 'Xem yêu cầu đã duyệt', onClick: () => navigate(requestLink(c.approved_request!)) }] : []),
        ...(can('withdraw') ? [{ key: 'withdraw', label: 'Withdraw', onClick: () => setOpen('withdraw') }] : []),
      ]} />
      <ConfirmBox open={open === 'apply'} title={`${TITLE[mode]} ${t.template_code} tại ${c.org_code} (${c.cycle_code})?`} confirm={TITLE[mode]}
        text={`Dùng ${what}. ${t.template_code} tại ${c.org_code} thành ${check?.out.status_after ?? 'Applied'} và hệ thống giao mục tiêu cho nhân viên của campus (Apply Template Library to Employee).`}
        onClose={close} onConfirm={() => write(applyCampus(t.template_code, c.org_code, mode, c.revision), `Đã ${TITLE[mode]} ${t.template_code} cho ${c.org_code}`).then(done)}>
        <div className="space-y-3">
          <AssignNote p={check?.out.assign} />
          <ResubmitNote r={check?.out.resubmit} />
        </div>
      </ConfirmBox>
      <ConfirmBox open={open === 'withdraw'} title={`Withdraw ${c.pending_request ?? ''}?`} confirm="Withdraw"
        text="Yêu cầu được rút; status về status ngay trước khi gửi (BR-41.3)." input={{ label: 'Lý do', note: 'Không bắt buộc' }}
        onClose={close} onConfirm={(why) => write(withdrawRequest(c.pending_request!, why), `Đã rút ${c.pending_request}`).then(done)} />
      <ProposalDrawer t={t} open={open === 'propose'} onClose={close} />
      {c.changes.length > 0 && <VersionDrawer t={t} open={open === 'version'} onClose={close} />}
    </>
  )
}

/** One or two lines under the header: what the Campus HR is looking at and what waits for him. */
export function CampusNotice({ t }: { t: Template }) {
  const c = t.campus!
  const notes: { text: string; tone: string }[] = []
  if (!c.working) notes.push({ tone: 'text-muted-foreground', text: `${c.cycle_code} không phải chu kỳ đang chạy mới nhất của ${c.org_code}: chỉ xem.` })
  if (c.approved_request && c.status === 'Approved') notes.push({ tone: 'text-primary', text: `${c.approved_request} đã được duyệt: bấm "Apply bản đã duyệt" để dùng bản này và giao mục tiêu (decision 0022).` })
  if (c.changes.length) notes.push({ tone: 'text-primary', text: `Bản gốc v${c.latest_version} có ${c.changes.length} thay đổi so với bản ${c.has_current ? 'đang dùng' : 'mang sang'} (v${c.base_version}): bấm "Xem thay đổi" để chọn Theo / Giữ (BR-40.3).` })
  if (!c.has_current && c.carried && c.status === 'New') notes.push({ tone: 'text-muted-foreground', text: `Chu kỳ mới: ${c.org_code} mang sẵn bản của chu kỳ trước (${c.carried}); bấm Apply là dùng lại, không cần duyệt (BR-40.7).` })
  else if (!c.has_current) notes.push({ tone: 'text-muted-foreground', text: `${c.org_code} chưa Apply trong ${c.cycle_code}: đang xem bản gốc v${c.latest_version}; chưa ai được giao mục tiêu từ template này.` })
  const firstApply = !!c.lock_date && !c.has_current && ['apply', 'apply_approved', 'apply_original'].some((a) => c.allowed_actions.includes(a))
  if (firstApply) notes.push({ tone: 'text-primary', text: `Đã qua ngày khóa ${fmt(c.lock_date ?? '')}: không gửi duyệt được nữa (BR-39.6). ${c.org_code} chưa Apply ${t.template_code} lần nào trong ${c.cycle_code}: lần Apply đầu vẫn bấm được tới hết ngày đóng Mid-Year, nhân viên chờ được giao ngay (BR-39.11).` })
  else if (c.lock_date && c.blocked.propose) notes.push({ tone: 'text-destructive', text: c.blocked.propose })
  if (c.status === 'Revoked') notes.push({ tone: 'text-muted-foreground', text: 'Template đang Revoked: campus không sửa, không gửi duyệt, không Apply (BR-38.4). Bản đang dùng giữ nguyên.' })
  return notes.length ? <div className="space-y-1">{notes.map((n) => <p key={n.text} role="status" className={`text-sm ${n.tone}`}>{n.text}</p>)}</div> : null
}
