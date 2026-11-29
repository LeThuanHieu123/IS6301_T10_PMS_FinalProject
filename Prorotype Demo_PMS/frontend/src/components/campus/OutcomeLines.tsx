import type { Outcome } from '@/data/campus'
import AssignNote from '@/components/campus/AssignNote'
import ResubmitNote from '@/components/campus/ResubmitNote'

/** What a proposal / a version answer will do, as the backend worked it out without saving (check): the lines New / Old
 *  of the request, or the campus part that stays when it is applied straight away, and the goal sheets that must be
 *  submitted again (BR-39.5: say it before confirming). */
export default function OutcomeLines({ out, base }: { out: Outcome; base: string }) {
  return <div className="space-y-3"><Lines out={out} base={base} /><AssignNote p={out.assign} /><ResubmitNote r={out.resubmit} /></div>
}

function Lines({ out, base }: { out: Outcome; base: string }) {
  if (out.lines.length === 0) return <p className="text-sm text-muted-foreground">Không có phần riêng nào: bản đang dùng là nguyên {base}.</p>
  return (
    <div className="max-h-72 overflow-y-auto rounded-lg border">
      <table className="w-full text-sm">
        <thead className="bg-muted/60 text-left text-muted-foreground">
          <tr><th className="px-3 py-2 font-normal">Thay đổi</th><th className="px-3 py-2 font-normal">{base}</th>
            <th className="px-3 py-2 font-normal">Campus</th><th className="px-3 py-2 font-normal">Ghi nhận</th></tr>
        </thead>
        <tbody>
          {out.lines.map((x) => (
            <tr key={x.key} className="border-t align-top">
              <td className="px-3 py-2 font-medium">{x.item}</td>
              <td className="px-3 py-2 text-muted-foreground">{x.old ?? '—'}</td>
              <td className="px-3 py-2">{x.new ?? '—'}</td>
              <td className="px-3 py-2 whitespace-nowrap">{x.note}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
