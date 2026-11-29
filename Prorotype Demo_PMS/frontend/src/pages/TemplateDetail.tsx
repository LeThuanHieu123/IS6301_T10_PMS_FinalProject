import { type ReactNode, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router'
import { Send, Undo2 } from 'lucide-react'
import { errorText } from '@/data/api'
import { deleteTemplate, publishTemplate, revokeTemplate, useTemplate } from '@/data/templates'
import { useTemplateWrite } from '@/data/useTemplateWrite'
import { fmt } from '@/lib/format'
import { stampText } from '@/lib/stamps'
import { useCycleParam, withCycle } from '@/lib/useCycleParam'
import CampusActions, { CampusNotice } from '@/components/campus/CampusActions'
import { requestLink } from '@/components/campus/RequestTable'
import ConfirmDelete from '@/components/config/ConfirmDelete'
import ChipList from '@/components/ds/ChipList'
import FieldList from '@/components/ds/FieldList'
import RichText from '@/components/ds/RichText'
import RowActions from '@/components/ds/RowActions'
import RubricTab from '@/components/template/RubricTab'
import StatusDialogs from '@/components/template/StatusDialogs'
import TemplateCampuses from '@/components/template/TemplateCampuses'
import TemplateDrawer, { type TemplateDrawerOpen } from '@/components/template/TemplateDrawer'
import TemplateHistory from '@/components/template/TemplateHistory'
import TemplateLines from '@/components/template/TemplateLines'
import PageHeader from '@/components/PageHeader'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'
import { Card, CardContent } from '@/components/ui/card'
import { Skeleton } from '@/components/ui/skeleton'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import CountBadge from '@/components/ds/CountBadge'

/** Menu 2.2, one template bản gốc (layout T): Thông tin, KRA & KPI, Rubric, Campus, History. Header (CR-013): the status
 *  button Publish (off with the reason while the two tiers are not 100%, a KPI is not Active or a rubric breaks the range
 *  rule) or Revoke (Published), then ⋮ with Sửa (Draft / Revoked, opens the drawer) and Xóa (Draft, Revoked without
 *  submitted goals). Buttons from the backend. A Campus HR (INC-4) sees the bản đang dùng of his campus, its status as
 *  badge and the buttons of the bản campus (CampusActions: Apply, Đề xuất thay đổi, Theo / Giữ a new version, Withdraw),
 *  in the cycle chosen on the list (?cycle=, decision 0022 B3); an older cycle is only looked at. */
export default function TemplateDetail() {
  const { code = '' } = useParams()
  const [cycle] = useCycleParam()
  const q = useTemplate(code, cycle)
  const navigate = useNavigate()
  const write = useTemplateWrite()
  const [dialog, setDialog] = useState<'publish' | 'revoke' | null>(null)
  const [confirm, setConfirm] = useState(false)
  const [drawer, setDrawer] = useState<TemplateDrawerOpen>(null)
  if (q.isLoading) return <Skeleton className="h-96 w-full" />
  if (q.isError || !q.data) return <p className="text-sm text-destructive">Không mở được template {code}: {errorText(q.error)}</p>
  const t = q.data
  const can = (a: string) => t.allowed_actions.includes(a)
  const showPublish = can('publish') || (t.blocked.publish && t.status !== 'Published')
  const c = t.campus
  const remove = async () => {
    const r = await write(deleteTemplate(t.template_code, t.revision), `Đã xóa ${t.template_code}`)
    setConfirm(false)
    if (!r.error) navigate(withCycle('/library/templates', cycle))
  }
  return (
    <div className="space-y-5">
      <PageHeader title={t.template_name} badge={c ? <StatusBadge entity="Campus Template" status={c.status} /> : <StatusBadge entity="Template" status={t.template_status} />}
        back={withCycle('/library/templates', cycle)} meta={[t.template_code, t.version != null && `Version ${t.version}`,
          c && `${c.org_code} · ${c.cycle_code}`, c && (c.current ? `bản đang dùng ${c.current}` : c.carried ? `mang sang ${c.carried}` : 'chưa Apply'),
          !c && t.published_date && `Publish ${fmt(t.published_date)} bởi ${t.published_by}`,
          t.updated && `Cập nhật lần cuối ${stampText(t.updated)}`]}
        actions={c ? <CampusActions t={t} /> : <>
          {can('revoke') && <Button variant="destructive" onClick={() => setDialog('revoke')}><Undo2 className="size-4" />Revoke</Button>}
          {showPublish && <Button disabled={!can('publish')} title={t.blocked.publish} onClick={() => setDialog('publish')}><Send className="size-4" />Publish</Button>}
          <RowActions label={t.template_code} actions={[
            ...(can('edit') ? [{ key: 'edit', label: 'Sửa', onClick: () => setDrawer({ mode: 'edit', code: t.template_code }) }] : []),
            ...(can('delete') ? [{ key: 'delete', label: 'Xóa', tone: 'destructive' as const, onClick: () => setConfirm(true) }] : []),
          ]} />
        </>} />
      {c && <CampusNotice t={t} />}
      {!c && !can('publish') && t.blocked.publish && t.status !== 'Published' && <p role="status" className="text-sm text-destructive">{t.blocked.publish}</p>}
      <Tabs defaultValue="lines">
        <TabsList>
          <TabsTrigger value="info">Thông tin</TabsTrigger>
          <TabsTrigger value="lines">KRA &amp; KPI</TabsTrigger>
          <TabsTrigger value="rubric">Rubric</TabsTrigger>
          <TabsTrigger value="campus">Campus<CountBadge n={t.campuses.length} /></TabsTrigger>
          <TabsTrigger value="history">History</TabsTrigger>
        </TabsList>
        <TabsContent value="info" className="pt-3">
          <Card><CardContent>
            <FieldList rows={[
              ['Mã template', <span className="font-mono">{t.template_code}</span>], ['Tên', t.template_name],
              ['Chức danh áp dụng', <ChipList items={t.designation_list.map((d) => `${d.code} · ${d.name}`)} max={8} />],
              ['Cơ sở áp dụng', <ChipList items={t.applicable_campus_codes} max={5} />],
              ['Mô tả', <RichText value={t.description} />],
              ['Version', t.version == null ? null : `v${t.version}${t.shown_version ? ` (đang xem bản đã publish v${t.shown_version})` : ''}`],
              ['Status', <StatusBadge entity="Template" status={t.template_status} />],
              ...(c ? [[`Status của ${c.org_code}`, <StatusBadge entity="Campus Template" status={c.status} />], ['Bản đang dùng', c.current ?? null],
                ['Yêu cầu đang chờ', c.pending_request ? <Link to={requestLink(c.pending_request)} className="font-mono text-primary hover:underline">{c.pending_request}</Link> : null],
              ] as [string, ReactNode][] : []),
              ['Publish', t.published_date ? `${fmt(t.published_date)} · ${t.published_by}` : null],
              ['Revoke', t.revoked_at ? `${fmt(t.revoked_at)} · ${t.revoked_by} · ${t.revoke_reason}` : null],
              ['Đã có goal sheet được Submit', t.has_submitted_goal ? 'Có (không xóa được, BR-38.7)' : 'Chưa'],
              ['Tạo', stampText(t.created)], ['Cập nhật lần cuối', stampText(t.updated)],
            ]} />
          </CardContent></Card>
        </TabsContent>
        <TabsContent value="lines" className="pt-3"><TemplateLines t={t} /></TabsContent>
        <TabsContent value="rubric" className="pt-3"><RubricTab t={t} /></TabsContent>
        <TabsContent value="campus" className="pt-3"><TemplateCampuses t={t} /></TabsContent>
        <TabsContent value="history" className="pt-3"><TemplateHistory code={t.template_code} campus={c?.org_code} /></TabsContent>
      </Tabs>
      <TemplateDrawer open={drawer} onClose={() => setDrawer(null)} />
      <StatusDialogs t={t} open={dialog} onClose={() => setDialog(null)}
        onPublish={() => write(publishTemplate(t.template_code, t.revision), `Đã publish ${t.template_code}`)}
        onRevoke={(reason) => write(revokeTemplate(t.template_code, t.revision, reason), `Đã revoke ${t.template_code}`)} />
      <ConfirmDelete open={confirm} onClose={() => setConfirm(false)} onConfirm={remove} confirm="Xóa template" title={`Xóa ${t.template_code}?`}
        text={`Template, các dòng KRA - KPI, rubric, các version và status của campus bị xóa hẳn; mã không cấp lại (BR-38.7).${t.delete_note ? ` ${t.delete_note}` : ''}`} />
    </div>
  )
}
