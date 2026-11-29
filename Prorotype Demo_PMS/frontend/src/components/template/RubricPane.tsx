import type { ReactNode } from 'react'
import { ChevronDown, Pencil, RotateCcw } from 'lucide-react'
import type { Level, RubricPart } from '@/data/templates'
import RubricGrid from '@/components/template/RubricGrid'
import { Button } from '@/components/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from '@/components/ui/dropdown-menu'

export const RESET: { part: RubricPart; label: string }[] = [
  { part: 'range', label: 'Chỉ achievement range' }, { part: 'description', label: 'Chỉ description' }, { part: 'both', label: 'Cả range và description' },
]

type Props = {
  label: string                 // aria-label of the section ("Rubric ACA-01", "Rubric chung TPL-AST")
  title: ReactNode
  meta: ReactNode
  note?: ReactNode
  editLabel: string
  rubric: Level[]
  progressType: string
  unit?: string | null
  actions: string[]             // rubric_actions from the backend: edit, reset
  onEdit: () => void
  onReset: (part: RubricPart) => void
}

/** One rubric on the Rubric tab: header, "Sửa" and "Reset To Default" (3 parts, BR-07.1) as the backend allows, then the
 *  10 levels. Used for a KPI line and for the rubric chung of the template (CR-011). */
export default function RubricPane({ label, title, meta, note, editLabel, rubric, progressType, unit, actions, onEdit, onReset }: Props) {
  return (
    <section className="min-w-0 space-y-3" aria-label={label}>
      <div className="flex flex-wrap items-start gap-3">
        <div className="min-w-0 flex-1">
          <div className="font-semibold">{title}</div>
          <div className="text-sm text-muted-foreground">{meta}</div>
          {note && <div className="mt-1 text-sm">{note}</div>}
        </div>
        {actions.includes('edit') && <Button variant="outline" onClick={onEdit}><Pencil className="size-4" />{editLabel}</Button>}
        {actions.includes('reset') && (
          <DropdownMenu modal={false}>{/* not modal: the confirm dialog it opens must not leave the page unclickable */}
            <DropdownMenuTrigger asChild><Button variant="destructive"><RotateCcw className="size-4" />Reset To Default<ChevronDown className="size-4" /></Button></DropdownMenuTrigger>
            <DropdownMenuContent align="end" className="w-60">
              {RESET.map((r) => <DropdownMenuItem key={r.part} onSelect={() => onReset(r.part)}>{r.label}</DropdownMenuItem>)}
            </DropdownMenuContent>
          </DropdownMenu>
        )}
      </div>
      <RubricGrid rubric={rubric} progressType={progressType} unit={unit} />
    </section>
  )
}
