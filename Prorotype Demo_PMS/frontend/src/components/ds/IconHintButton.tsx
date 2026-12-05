import type { ReactNode } from 'react'
import { Button } from '@/components/ui/button'
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/tooltip'

type Props = { label: string; onClick: () => void; children: ReactNode }

/** A button that shows only its icon (decision 0031 F4, e.g. "Xem hạn Mid-Year" next to the Mid-Year / Year-End switch):
 *  the words appear in a tooltip on hover and on keyboard focus, and are its name for screen readers (aria-label).
 *  44 px square with the corner of the segmented switch (lib/segmented.ts), so the two sit level in one row. */
export default function IconHintButton({ label, onClick, children }: Props) {
  return (
    <TooltipProvider delayDuration={150}>
      <Tooltip>
        <TooltipTrigger asChild>
          <Button type="button" variant="outline" size="icon" aria-label={label} onClick={onClick}
            className="size-11 rounded-xl text-muted-foreground hover:text-primary [&_svg:not([class*='size-'])]:size-5">{children}</Button>
        </TooltipTrigger>
        <TooltipContent side="top" sideOffset={6}>{label}</TooltipContent>
      </Tooltip>
    </TooltipProvider>
  )
}
