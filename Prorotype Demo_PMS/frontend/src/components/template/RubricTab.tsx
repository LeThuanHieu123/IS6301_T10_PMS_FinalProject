import { useState } from 'react'
import { type RubricPart, type Template, editRubric, editRubricChung, resetRubric, resetRubricChung } from '@/data/templates'
import { useTemplateWrite } from '@/data/useTemplateWrite'
import { FOCUS_RING } from '@/lib/focus'
import ConfirmDelete from '@/components/config/ConfirmDelete'
import StatusBadge from '@/components/StatusBadge'
import RubricEditDrawer, { type RubricSubject } from '@/components/template/RubricEditDrawer'
import RubricPane, { RESET } from '@/components/template/RubricPane'

const CHUNG = 'rubric-chung'

/** Tab "Rubric" of a template. Left: the rubric chung of the template (CR-011), then each KPI line; right: the chosen
 *  rubric. Corporate HR edits on a Draft or Revoked template (PM-08, BR-06.1): saving the rubric chung moves every KPI
 *  line still Default (backend); a KPI line edited on its own becomes Customized and keeps its levels. Reset To Default
 *  by part (BR-07.1): a KPI line goes back to the rubric chung, the rubric chung to Rating_Scale. Buttons from the
 *  backend (rubric_actions). */
export default function RubricTab({ t }: { t: Template }) {
  const lines = t.kras.flatMap((k) => k.kpis)
  const rc = t.rubric_chung
  const [code, setCode] = useState(rc ? CHUNG : (lines[0]?.kpi_code ?? ''))
  const [editing, setEditing] = useState(false)
  const [reset, setReset] = useState<RubricPart | null>(null)
  const write = useTemplateWrite()
  const kpi = lines.find((p) => p.kpi_code === code)
  const onChung = !!rc && !kpi
  if (!rc && !kpi) return <p className="text-sm text-muted-foreground">Template chưa có KPI nào nên chưa có rubric. KRA không có rubric (BR-03.1).</p>
  const follow = lines.filter((p) => p.rubric_status === 'Default').map((p) => p.kpi_code)
  const own = lines.filter((p) => p.rubric_status !== 'Default').map((p) => p.kpi_code)
  const subject: RubricSubject | null = !editing ? null : onChung
    ? { title: `Sửa rubric chung của ${t.template_code}`, progressType: 'Percentage', rubric: rc!.rubric,
        note: `Range tính theo % so với target (KPI Number: % × target). Lưu thì ${follow.length} KPI còn Default đổi theo; KPI đã sửa riêng giữ nguyên.` }
    : { title: `Sửa rubric ${kpi!.kpi_code} · ${kpi!.kpi_name}`, progressType: kpi!.progress_type, unit: kpi!.unit, rubric: kpi!.rubric,
        note: kpi!.progress_type === 'Number' ? `KPI Number: range theo đơn vị của KPI (${kpi!.unit ?? ''}), target ${kpi!.target}.` : 'Range tính theo % so với target.' }
  const name = onChung ? 'rubric chung' : `rubric ${kpi!.kpi_code}`
  const doReset = async () => {
    if (!reset) return
    await write(onChung ? resetRubricChung(t.template_code, t.revision, reset) : resetRubric(t.template_code, kpi!.kpi_code, t.revision, reset),
      `Đã reset ${name} về mặc định`)
    setReset(null)
  }
  const navItem = (key: string, label: string, status: string) => (
    <button key={key} type="button" aria-current={key === code || undefined} onClick={() => setCode(key)}
      className={`flex w-full items-center justify-between gap-2 rounded-lg px-2 py-1.5 text-left text-sm hover:bg-accent ${FOCUS_RING} ${key === code ? 'bg-primary/10 font-semibold text-primary' : ''}`}>
      <span className={key === CHUNG ? '' : 'font-mono text-xs'}>{label}</span>
      <span className={`text-xs ${status !== 'Default' ? 'text-primary' : 'text-muted-foreground'}`}>{status}</span>
    </button>
  )
  return (
    <div className="space-y-3">
      {!t.allowed_actions.includes('edit_rubric') && t.blocked.edit_rubric && <p className="text-sm text-muted-foreground">{t.blocked.edit_rubric}</p>}
      <div className="grid gap-4 lg:grid-cols-[15rem_1fr]">
        <nav aria-label="Rubric của template" className="space-y-3">
          {rc && <div>{navItem(CHUNG, 'Rubric chung', rc.rubric_status)}</div>}
          {t.kras.map((k) => (
            <div key={k.kra_code}>
              <div className="px-2 pb-1 text-xs font-semibold text-muted-foreground">{k.kra_code} {k.kra_name}</div>
              {k.kpis.map((p) => navItem(p.kpi_code, p.kpi_code, t.campus && p.rubric_campus ? `Riêng ${t.campus.org_code}` : p.rubric_status))}
            </div>
          ))}
        </nav>
        {onChung ? (
          <RubricPane label={`Rubric chung ${t.template_code}`} title={`Rubric chung của ${t.template_code}`} editLabel="Sửa rubric chung"
            meta={<>Theo % so với target · rubric <StatusBadge entity="Rubric" status={rc!.rubric_status} /></>}
            note={<>KPI còn Default đổi theo rubric chung: <b>{follow.join(', ') || 'không có'}</b>. KPI đã sửa riêng giữ rubric của mình: {own.join(', ') || 'không có'}.</>}
            rubric={rc!.rubric} progressType="Percentage" actions={rc!.rubric_actions} onEdit={() => setEditing(true)} onReset={setReset} />
        ) : (
          <RubricPane label={`Rubric ${kpi!.kpi_code}`} title={`${kpi!.kpi_code} · ${kpi!.kpi_name}`} editLabel="Sửa rubric"
            meta={<>{kpi!.progress_type} · {kpi!.direction} · target {kpi!.target ?? '—'} {kpi!.unit ?? ''} · rubric <StatusBadge entity="Rubric" status={kpi!.rubric_status} />
              {kpi!.rubric_status === 'Default' && rc && ' · theo rubric chung'}</>}
            rubric={kpi!.rubric} progressType={kpi!.progress_type} unit={kpi!.unit} actions={kpi!.rubric_actions} onEdit={() => setEditing(true)} onReset={setReset} />
        )}
      </div>
      <RubricEditDrawer subject={subject} onClose={() => setEditing(false)}
        onSave={(levels) => write(onChung ? editRubricChung(t.template_code, t.revision, levels) : editRubric(t.template_code, kpi!.kpi_code, t.revision, levels),
          onChung ? `Đã lưu rubric chung; ${follow.length} KPI còn Default đổi theo` : `Đã lưu rubric ${kpi!.kpi_code}`)} />
      <ConfirmDelete open={!!reset} onClose={() => setReset(null)} onConfirm={doReset} confirm="Reset To Default"
        title={`Reset ${name}: ${RESET.find((r) => r.part === reset)?.label.toLowerCase() ?? ''}?`}
        text={onChung
          ? 'Phần được chọn của cả 10 mức về thang 10 mức (Rating_Scale); reset range thì mọi mức bật lại. KPI còn Default đổi theo (BR-07.1).'
          : 'Phần được chọn của cả 10 mức về rubric chung của template (KPI Number: % × target). Reset cả hai thì rubric về Default và lại theo rubric chung (BR-07.1).'} />
    </div>
  )
}
