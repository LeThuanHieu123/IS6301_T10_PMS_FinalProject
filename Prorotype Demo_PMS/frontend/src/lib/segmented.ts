import { FOCUS_RING } from '@/lib/focus'

/** One size and one look for every segmented switch (decision 0031 F2, CR-028 vòng 3, standard section 7):
 *  - the tabs of a page (`components/ui/tabs.tsx`, default variant): Mid-Year / Year-End of menu 5, 6; Mục tiêu / Mid-Year /
 *    Thông tin / History of menu 3 and every detail page;
 *  - the button groups of 7.1 (Theo tổ chức / Theo quan hệ báo cáo, Xếp ngang / Xếp dọc).
 *  Track 44 px high, white with a border; each part 16 px text with 16 px padding; the chosen part Rose text (5.1 : 1 on
 *  its Rose 10% ground), semibold, with a thin Rose border. `components/ui/tabs.tsx` writes the same classes for its default
 *  variant (it needs them behind a variant prefix); change both together. Never wider than its row: on a phone (375 px) the
 *  words of a part wrap (the track grows), a row of tabs scrolls inside itself; the page never scrolls sideways. */
export const SEGMENT_TRACK = 'inline-flex min-h-11 w-fit max-w-full items-stretch gap-1 rounded-xl border bg-card p-1 shadow-xs'

export const segmentItem = (on: boolean) => `inline-flex min-w-0 items-center justify-center gap-2 rounded-lg border px-4 py-1 text-center text-base whitespace-normal transition-colors sm:whitespace-nowrap ${FOCUS_RING} ${on
  ? 'border-primary/30 bg-primary/10 font-semibold text-primary'
  : 'border-transparent font-medium text-muted-foreground hover:bg-accent hover:text-foreground'}`
