import type { ReactNode } from 'react'
import { Label } from '@/components/ui/label'

type Props = { id: string; label: string; required?: boolean; error?: string; note?: ReactNode; children: ReactNode; className?: string }

/** One form input with its label above and its reason below (standard section 9). The label is the title of the data
 *  field: grey, regular, with a red * when the field must be filled to save (CR-014 mục 4); the value in the input is
 *  ink and one size bigger. The error is red text tied to the input by aria-describedby; `note` is a quiet line such as
 *  why a field is locked. The input sets aria-invalid={!!error} and aria-describedby={`${id}-msg`}. The label has id
 *  `${id}-label` (MultiSelect, Combobox use it). */
export default function FormField({ id, label, required, error, note, children, className }: Props) {
  return (
    <div className={`space-y-1.5 ${className ?? ''}`}>
      <Label id={`${id}-label`} htmlFor={id} className="gap-1 font-normal text-muted-foreground">
        {label}{required && <span aria-hidden className="text-destructive">*</span>}
      </Label>
      {children}
      {(error || note) && (
        <p id={`${id}-msg`} className={`text-xs ${error ? 'text-destructive' : 'text-muted-foreground'}`}>{error ?? note}</p>
      )}
    </div>
  )
}
