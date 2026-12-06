import { useMemo, useState } from 'react'
import MidYearPanel from '@/components/midyear/MidYearPanel'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

type Props = {
  gsId: string
  place: 'self' | 'rater'                  // menu 6 rates the employee side, menu 5 the L1 side
  actions: HTMLElement | null              // the spot in the page title row where Comment / Trao đổi với HR and Submit go (decision 0031 F3)
  value?: string                           // the open phase when the page picks it (PR #3: Year-End first from Year-End on)
  onValueChange?: (v: string) => void
}

/** The switch Mid-Year / Year-End of menu 5 and 6 (segmented, one size for the app: lib/segmented.ts, decision 0031 F2) and
 *  the block of the chosen phase. Both blocks get the same spots (decision 0033 B0, B1): right after the switch the icon
 *  button "Xem hạn Mid-Year" / "Xem hạn Year-End" (decision 0031 F4), and in the title row Comment (Mid-Year) or "Trao đổi
 *  với HR" (Year-End) with the Submit of the side. Only the block of the open tab is mounted, so its buttons go with it. */
export default function ReviewPhases({ gsId, place, actions, value, onValueChange }: Props) {
  const [nextToSwitch, setNextToSwitch] = useState<HTMLElement | null>(null)
  const slots = useMemo(() => ({ actions, nextToSwitch }), [actions, nextToSwitch])   // stable for the memo'd header
  return (
    <Tabs defaultValue="mid-year" value={value} onValueChange={onValueChange}>
      <div className="flex flex-wrap items-center gap-2">
        <TabsList aria-label="Giai đoạn đánh giá">
          <TabsTrigger value="mid-year">Mid-Year</TabsTrigger>
          <TabsTrigger value="year-end">Year-End</TabsTrigger>
        </TabsList>
        <div ref={setNextToSwitch} data-slot="phase-aside" className="contents" />
      </div>
      <TabsContent value="mid-year" className="pt-3">
        <MidYearPanel gsId={gsId} place={place} slots={slots} />
      </TabsContent>
      <TabsContent value="year-end" className="pt-3">
        <MidYearPanel gsId={gsId} place={place} slots={slots} phase="YE" />
      </TabsContent>
    </Tabs>
  )
}
