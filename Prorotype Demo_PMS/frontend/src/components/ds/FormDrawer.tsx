import type { ReactNode } from 'react'
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from '@/components/ui/sheet'

type Size = 'sm' | 'md' | 'lg'
type Props = { open: boolean; onClose: () => void; title: string; description?: ReactNode; size?: Size; children: ReactNode }

const HOLDS = '[&>*]:shrink-0 [&>*:has([data-slot=form-actions])]:flex [&>*:has([data-slot=form-actions])]:flex-1 '
  + '[&>*:has([data-slot=form-actions])]:flex-col'
const WIDTH: Record<Size, string> = {
  sm: 'data-[side=right]:sm:max-w-[30rem]', md: 'data-[side=right]:sm:max-w-[45rem]', lg: 'data-[side=right]:sm:max-w-[65rem]',
}

/** Every create / edit / clone form of PMS opens here, sliding in from the right (decision 0013 A3, standard section 9).
 *  Title and one sentence on top, the fields in a scrolling body; the form ends with <FormActions>, always at the bottom of
 *  the drawer (CR-034, decision 0036 B13, like the KPI drawer): stuck to the bottom while the body scrolls, and pushed
 *  down there when the body is short, never in the middle. The body is a column; a child that holds the actions (a form
 *  component with its own root) grows to the bottom too. A form opened from a form (template → "Tạo KPI mới") is a
 *  second drawer on top of the first. */
export default function FormDrawer({ open, onClose, title, description, size = 'md', children }: Props) {
  return (
    <Sheet open={open} onOpenChange={(o) => !o && onClose()}>
      <SheetContent side="right" className={`w-full gap-0 p-0 data-[side=right]:w-full ${WIDTH[size]}`}>
        <SheetHeader className="border-b px-6 py-5 pr-14">
          <SheetTitle className="text-lg font-semibold">{title}</SheetTitle>
          {description && <SheetDescription>{description}</SheetDescription>}
        </SheetHeader>
        <div className={`flex flex-1 flex-col overflow-y-auto px-6 pt-5 ${HOLDS}`}>{children}</div>
      </SheetContent>
    </Sheet>
  )
}

/** "Hủy" + the main button at the end of a form; inside a FormDrawer it stays at the bottom of the drawer, above a line. */
export function FormActions({ children }: { children: ReactNode }) {
  return (
    <>
      <div aria-hidden className="h-6 shrink-0" />
      <div data-slot="form-actions" className="sticky bottom-0 z-10 -mx-6 mt-auto flex shrink-0 justify-end gap-2 border-t bg-popover px-6 py-4">
        {children}
      </div>
    </>
  )
}
