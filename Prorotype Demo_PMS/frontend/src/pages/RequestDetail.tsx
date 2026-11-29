import { useEffect, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router'
import { Check, Undo2, X } from 'lucide-react'
import { errorText } from '@/data/api'
import { approveRequest, rejectRequest, useRequest, withdrawRequest } from '@/data/campus'
import { useTemplateWrite } from '@/data/useTemplateWrite'
import { fmt } from '@/lib/format'
import { stampText } from '@/lib/stamps'
import ConfirmBox from '@/components/ds/ConfirmBox'
import { ChangeDot } from '@/components/campus/ChangeNote'
import RejectDrawer from '@/components/campus/RejectDrawer'
import RequestKras from '@/components/campus/RequestKras'
import RequestLines from '@/components/campus/RequestLines'
import RequestRubrics from '@/components/campus/RequestRubrics'
import ChipList from '@/components/ds/ChipList'
import FieldList from '@/components/ds/FieldList'
import RichText from '@/components/ds/RichText'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import CountBadge from '@/components/ds/CountBadge'

type Open = 'approve' | 'reject' | 'withdraw' | null

/** Menu 2.2, one request of a campus (REQ-…; docx 5.2 C, F; CR-018 decision 0018 B4): the whole template the campus
 *  proposes in the tabs of a template (Thông tin, KRA & KPI, Rubric), what the request changes framed with New / Old and
 *  a dot on the tabs that hold changes, like the sample UI. Corporate HR: Duyệt (whole request, BR-11.2) or Từ chối
 *  (reason required, per line too, BR-11.1); Campus HR of that campus: Withdraw while it waits (BR-41.3). Buttons from
 *  the backend (allowed_actions); a second Corporate HR sees who handled it (DR-06). ?act=approve|reject (from the ⋮ of
 *  tab Yêu cầu sửa đổi) opens the box straight away. */
export default function RequestDetail() {
  const { code = '' } = useParams()
  const [params, setParams] = useSearchParams()
  const q = useRequest(code)
  const write = useTemplateWrite()
  const [open, setOpen] = useState<Open>(null)
  const act = params.get('act')
  useEffect(() => {
    if (!q.data || !act) return                     // wait for the request: the box opens only if the backend allows it
    if ((act === 'approve' || act === 'reject') && q.data.allowed_actions.includes(act)) setOpen(act)
    setParams({}, { replace: true })
  }, [q.data, act]) // eslint-disable-line react-hooks/exhaustive-deps
  if (q.isLoading) return <Skeleton className="h-96 w-full" />
  if (q.isError || !q.data) return <p className="text-sm text-destructive">Không mở được yêu cầu {code}: {errorText(q.error)}</p>
  const r = q.data
  const t = r.template
  const can = (a: string) => r.allowed_actions.includes(a)
  const blocked = r.status === 'Waiting Approval' ? r.blocked.approve : undefined
  const done = async (out: { error?: unknown }) => { if (!out.error) setOpen(null); return out }
  const inLines = r.lines.some((x) => !x.key.startsWith('rubric:'))
  const inRubric = r.lines.some((x) => x.key.startsWith('rubric:'))
  return (
    <div className="space-y-5">
      <PageHeader title={`Yêu cầu sửa đổi: ${r.template_name}`} badge={<StatusBadge entity="Campus Request" status={r.status} />}
        back="/library/templates?tab=requests" meta={[r.req_code, `${r.org_code} · ${r.org_name}`, `Gửi ${fmt(r.requested_at)} · ${r.requested_by}`,
          `Global Version áp dụng v${r.base_version}`, r.updated && `Cập nhật lần cuối ${stampText(r.updated)}`]}
        actions={<>
          {can('reject') && <Button variant="destructive" onClick={() => setOpen('reject')}><X className="size-4" />Từ chối</Button>}
          {(can('approve') || (blocked && can('reject'))) && (
            <Button disabled={!can('approve')} title={blocked} onClick={() => setOpen('approve')}><Check className="size-4" />Duyệt</Button>
          )}
          {can('withdraw') && <Button variant="destructive" onClick={() => setOpen('withdraw')}><Undo2 className="size-4" />Withdraw</Button>}
        </>} />
      {blocked && can('reject') && <p role="status" className="text-sm text-destructive">{blocked}</p>}
      <Tabs defaultValue={inLines ? 'lines' : inRubric ? 'rubric' : 'info'}>
        <TabsList>
          <TabsTrigger value="info">Thông tin</TabsTrigger>
          <TabsTrigger value="lines" className="gap-2">KRA &amp; KPI{inLines && <ChangeDot />}</TabsTrigger>
          <TabsTrigger value="rubric" className="gap-2">Rubric{inRubric && <ChangeDot />}</TabsTrigger>
        </TabsList>
        <TabsContent value="info" className="space-y-4 pt-3">
          <Card><CardContent>
            <FieldList rows={[
              ['Mã yêu cầu', <span className="font-mono">{r.req_code}</span>],
              ['Template', r.template_open
                ? <Link to={`/library/templates/${r.template_code}`} className="font-medium text-primary hover:underline">{r.template_code} · {r.template_name}</Link>
                : `${r.template_code} · ${r.template_name}`],
              ['Chức danh áp dụng', <ChipList items={t.designation_list.map((d) => `${d.code} · ${d.name}`)} max={8} />],
              ['Cơ sở áp dụng', <ChipList items={t.applicable_campus_codes} max={5} />],
              ['Campus gửi', `${r.org_code} · ${r.org_name}`], ['Global Version áp dụng', `v${r.base_version}`],
              ['Status', <StatusBadge entity="Campus Request" status={r.status} />],
              ['Status của template ở campus trước khi gửi', <StatusBadge entity="Campus Template" status={r.status_before} />],
              ['Người gửi', `${r.requested_by} · ${fmt(r.requested_at)}`],
              ['Người xử lý', r.reviewed_at ? `${r.reviewed_by ?? r.requested_by} · ${fmt(r.reviewed_at)}` : null],
              ['Lý do / nhận xét', r.review_comment],
              ['Ghi chú', <RichText value={r.note} />],
              ['Tạo', stampText(r.created)], ['Cập nhật lần cuối', stampText(r.updated)],
            ]} />
          </CardContent></Card>
          <section aria-label="Tóm tắt thay đổi" className="space-y-2">
            <h3 className="flex items-center gap-2 text-base font-semibold">Tóm tắt thay đổi<CountBadge n={r.lines.length} /></h3>
            <RequestLines r={r} />
          </section>
        </TabsContent>
        <TabsContent value="lines" className="pt-3"><RequestKras r={r} /></TabsContent>
        <TabsContent value="rubric" className="pt-3"><RequestRubrics r={r} /></TabsContent>
      </Tabs>
      <ConfirmBox open={open === 'approve'} title={`Duyệt ${r.req_code}?`} confirm="Duyệt"
        text={`Duyệt cả yêu cầu: ${r.template_code} tại ${r.org_code} thành Approved (BR-10.3, BR-11.2). Bản đang dùng chưa đổi: Campus HR được báo và bấm Apply bản đã duyệt thì mới có hiệu lực và hệ thống giao mục tiêu (decision 0022).`}
        input={{ label: 'Nhận xét', note: 'Không bắt buộc' }} onClose={() => setOpen(null)}
        onConfirm={(c) => write(approveRequest(r.req_code, c), `Đã duyệt ${r.req_code}`).then(done)} />
      <ConfirmBox open={open === 'withdraw'} title={`Withdraw ${r.req_code}?`} confirm="Withdraw"
        text={`Yêu cầu thành Withdrawn, ${r.template_code} tại ${r.org_code} về ${r.status_before} (BR-41.3).`}
        input={{ label: 'Lý do', note: 'Không bắt buộc' }} onClose={() => setOpen(null)}
        onConfirm={(x) => write(withdrawRequest(r.req_code, x), `Đã rút ${r.req_code}`).then(done)} />
      <RejectDrawer r={r} open={open === 'reject'} onClose={() => setOpen(null)}
        onReject={(reason, lines) => write(rejectRequest(r.req_code, reason, lines), `Đã từ chối ${r.req_code}`).then(done)} />
    </div>
  )
}
