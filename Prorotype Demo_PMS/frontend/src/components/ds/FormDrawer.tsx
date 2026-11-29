import type { ReactNode } from 'react'
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from '@/components/ui/sheet'

type Size = 'sm' | 'md' | 'lg'
type Props = { open: boolean; onClose: () => void; title: string; description?: ReactNode; size?: Size; children: ReactNode }

const WIDTH: Record<Size, string> = {
  sm: 'data-[side=right]:sm:max-w-[30rem]', md: 'data-[side=right]:sm:max-w-[45rem]', lg: 'data-[side=right]:sm:max-w-[65rem]',
}

/** Every create / edit / clone form of PMS opens here, sliding in from the right (decision 0013 A3, standard section 9).
 *  Title and one sentence on top, the fields in a scrolling body; the form ends with <FormActions> stuck to the bottom.
 *  A form opened from a form (template → "Tạo KPI mới") is a second drawer on top of the first. */
export default function FormDrawer({ open, onClose, title, description, size = 'md', children }: Props) {
  return (
    <Sheet open={open} onOpenChange={(o) => !o && onClose()}>
      <SheetContent side="right" className={`w-full gap-0 p-0 data-[side=right]:w-full ${WIDTH[size]}`}>
        <SheetHeader className="border-b px-6 py-5 pr-14">
          <SheetTitle className="text-lg font-semibold">{title}</SheetTitle>
          {description && <SheetDescription>{description}</SheetDescription>}
        </SheetHeader>
        <div className="flex-1 overflow-y-auto px-6 pt-5">{children}</div>
      </SheetContent>
    </Sheet>
  )
}

/** "Hủy" + the main button at the end of a form; inside a FormDrawer it sticks to the bottom of the drawer. */
export function FormActions({ children }: { children: ReactNode }) {
  return <div className="sticky bottom-0 z-10 -mx-6 mt-6 flex justify-end gap-2 border-t bg-popover px-6 py-4">{children}</div>
}
