import { useEffect, useState } from 'react'
import { Check, ChevronLeft, ChevronRight } from 'lucide-react'
import type { useSideDraft } from '@/data/useSideDraft'
import type { MidYear, MyKpi, Side } from '@/data/midyear'
import { phaseOf } from '@/data/yearend'
import { flatKpis } from '@/lib/review'
import ConfirmBox from '@/components/ds/ConfirmBox'
import CountBadge from '@/components/ds/CountBadge'
import CommentPane from '@/components/midyear/CommentPane'
import KpiReviewTab from '@/components/midyear/KpiReviewTab'
import { Button } from '@/components/ui/button'
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from '@/components/ui/sheet'
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs'

export type DrawerTab = 'review' | 'comment'
type Props = {
  b: MidYear; code: string | null; tab: DrawerTab; editing: Side | null; draft: ReturnType<typeof useSideDraft>
  errors: Record<string, string>; busy: boolean
  onTab: (t: DrawerTab) => void; onGo: (code: string) => void; onClose: () => void; onDone: (b: MidYear) => void
  onSave: (kpi: string) => Promise<boolean>; onRubric: (k: MyKpi) => void
}

/** The drawer of one KPI (decision 0027 B6, decision 0028 B2; sample UI 3 - 6): 896 px wide, slides in from the right, tabs "Đánh giá" (✓ when the side being
 *  rated has the number, the level and the nhận xét it needs) and "Comment" (with its number). Foot: "‹ Trước", "KPI 2 / 10",
 *  "Sau ›" in the order of the table, so the next KPI is one click away without closing; Hủy and Lưu when the reader rates, only
 *  Đóng otherwise. Lưu is never off (decision 0033 B3): it saves the draft as shown, a suggested level not saved yet too (D1);
 *  with nothing to save (an empty draft, C4, or nothing changed) it does nothing. Moving on with a change not saved saves it first (and stays on the KPI, showing the
 *  reason, if refused); a suggested level alone does not move with Trước / Sau (D1). Closing with a change asks "Bỏ thay đổi
 *  chưa lưu?". The frames KRA (closed) and KPI (open) of the tab Đánh giá keep their state while
 *  Trước / Sau move on, and start again as at first when the drawer is opened again. The backend decides what may be saved (allowed_actions). */
export default function KpiDrawer({ b, code, tab, editing, draft, errors, busy, onTab, onGo, onClose, onDone, onSave, onRubric }: Props) {
  const [ask, setAsk] = useState(false)
  const [frames, setFrames] = useState({ kra: false, kpi: true })        // KRA closed, KPI open; kept while Trước / Sau move on
  const flat = flatKpis(b)
  const at = flat.findIndex((x) => x.kpi.kpi_code === code)
  const item = at >= 0 ? flat[at] : null
  const code0 = item?.kpi.kpi_code ?? ''
  const raw = editing && item ? draft.draft[code0] ?? null : null
  const edit = raw && { ...raw, level: draft.levelOf(code0) }            // what the form shows: the suggestion when no level (D1)
  const dirty = !!item && !!editing && draft.isDirty(code0)
  const prefilled = !!item && !!editing && draft.isPrefilled(code0)
  const kept = dirty ? edit : raw                                         // what stays when Trước / Sau move on: ✓ on the tab
  const complete = !!kept && kept.achievement.trim() !== '' && !!kept.level && (kept.level === kept.hint?.suggested || !!kept.note.trim())
  const canFile = !!editing && b.allowed_actions.includes(editing === 'Employee' ? 'file_self' : 'file_l1')
  useEffect(() => { if (!code) setFrames({ kra: false, kpi: true }) }, [code])   // a drawer opened again starts as at first
  const close = () => (dirty ? setAsk(true) : onClose())
  const go = async (to: number) => {
    if (!item || !flat[to]) return
    if (dirty && !(await onSave(item.kpi.kpi_code))) return
    onGo(flat[to].kpi.kpi_code)
  }
  const saveNow = async () => {
    if (!item) return
    if (dirty || prefilled) await onSave(item.kpi.kpi_code)                 // nothing typed nor suggested: nothing to do (C4)
  }
  const discard = async () => {
    if (item) draft.reset(item.kpi.kpi_code)
    setAsk(false)
    onClose()
  }
  return (
    <Sheet open={!!item} onOpenChange={(o) => !o && close()}>
      <SheetContent side="right" className="w-full gap-0 p-0 data-[side=right]:w-full data-[side=right]:sm:max-w-4xl">
        {item && (
          <>
            <SheetHeader className="space-y-3 border-b px-8 pt-5 pr-14 pb-0">
              <SheetTitle className="flex flex-wrap items-center gap-2 text-lg font-semibold">
                {item.kpi.kpi_name}<span className="rounded-md bg-muted px-2 py-0.5 font-mono text-xs font-medium text-muted-foreground">{item.kpi.kpi_code}</span>
              </SheetTitle>
              <SheetDescription className="sr-only">{phaseOf(b) === 'MY' ? 'Đánh giá và comment' : 'Đánh giá Year-End'} của KPI {item.kpi.kpi_code}</SheetDescription>
              <Tabs value={tab} onValueChange={(v) => onTab(v as DrawerTab)}>
                <TabsList variant="line" className="h-10 w-full justify-start gap-4 p-0">
                  <TabsTrigger value="review" className="flex-none gap-1.5 rounded-none px-1">
                    {complete && <Check aria-hidden className="size-4 text-green-600" strokeWidth={3} />}Đánh giá{complete && <span className="sr-only"> (đã đủ)</span>}
                  </TabsTrigger>
                  {phaseOf(b) === 'MY' && <TabsTrigger value="comment" className="flex-none gap-1.5 rounded-none px-1">
                    Comment{item.kpi.comment_count > 0 && <CountBadge n={item.kpi.comment_count} />}
                  </TabsTrigger>}
                </TabsList>
              </Tabs>
            </SheetHeader>
            {tab === 'review'
              ? <div role="tabpanel" className="min-h-0 flex-1 overflow-y-auto px-8 py-6">
                  <KpiReviewTab b={b} kra={item.kra} k={item.kpi} editing={editing} edit={edit} error={errors[item.kpi.kpi_code]} canFile={canFile}
                    kraOpen={frames.kra} kpiOpen={frames.kpi} onKra={() => setFrames({ ...frames, kra: !frames.kra })} onKpi={() => setFrames({ ...frames, kpi: !frames.kpi })}
                    onDone={onDone} onRubric={() => onRubric(item.kpi)} onAchievement={(v) => draft.setAchievement(item.kpi.kpi_code, v)}
                    onLevel={(v) => draft.setLevel(item.kpi.kpi_code, v)} onNote={(v) => draft.setNote(item.kpi.kpi_code, v)} />
                </div>
              : <div role="tabpanel" className="flex min-h-0 flex-1 flex-col">
                  <CommentPane b={b} kpi={item.kpi.kpi_code} items={item.kpi.comments} onDone={onDone} empty="Chưa có comment nào cho KPI này." />
                </div>}
            <div className="flex flex-wrap items-center justify-between gap-2 border-t bg-popover px-8 py-3">
              <div className="flex items-center gap-1" role="group" aria-label="Chuyển KPI">
                <Button type="button" variant="outline" size="sm" disabled={at <= 0 || busy} onClick={() => go(at - 1)}><ChevronLeft className="size-4" />Trước</Button>
                <span className="px-2 text-sm text-muted-foreground tabular-nums" aria-live="polite">KPI {at + 1} / {flat.length}</span>
                <Button type="button" variant="outline" size="sm" disabled={at >= flat.length - 1 || busy} onClick={() => go(at + 1)}>Sau<ChevronRight className="size-4" /></Button>
              </div>
              <div className="flex gap-2">
                {editing
                  ? <><Button type="button" variant="outline" onClick={close}>Hủy</Button>
                      <Button type="button" disabled={busy} onClick={saveNow}>Lưu</Button></>
                  : <Button type="button" variant="outline" onClick={onClose}>Đóng</Button>}
              </div>
            </div>
          </>
        )}
      </SheetContent>
      <ConfirmBox open={ask} onClose={() => setAsk(false)} onConfirm={discard} confirm="Bỏ thay đổi" title="Bỏ thay đổi chưa lưu?"
        text="Số achievement, mức hoặc nhận xét bạn vừa nhập chưa được lưu nháp. Bỏ đi thì mất phần vừa nhập." />
    </Sheet>
  )
}
