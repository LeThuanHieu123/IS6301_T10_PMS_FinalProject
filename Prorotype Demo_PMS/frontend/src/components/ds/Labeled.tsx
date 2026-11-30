import type { ReactNode } from 'react'

/** A value with its label above it (CR-026 mục B, standard section 3 "Nhãn khác giá trị"): the label is the quiet 14 px grey
 *  text, the value the 15 px ink one. One group of information per `Labeled`, so a drawer or a card reads line by line. */
export default function Labeled({ label, children, className = '' }: { label: string; children: ReactNode; className?: string }) {
  return (
    <div className={`min-w-0 ${className}`}>
      <div className="text-sm text-muted-foreground">{label}</div>
      <div className="mt-1 text-value text-foreground">{children}</div>
    </div>
  )
}
