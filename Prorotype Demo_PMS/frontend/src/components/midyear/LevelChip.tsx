/** The level a side picked, as a small chip ("3A"); a dash when none yet. */
export default function LevelChip({ code, title }: { code: string | null | undefined; title?: string }) {
  if (!code) return <span className="text-muted-foreground">—</span>
  return <span title={title} className="inline-flex h-6 min-w-9 items-center justify-center rounded-full bg-secondary px-2.5 text-xs font-semibold text-secondary-foreground">{code}</span>
}
