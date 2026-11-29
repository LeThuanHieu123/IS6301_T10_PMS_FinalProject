/** One look for every form control (standard section 9, CR-010): Input, Textarea, Select, MultiSelect and Combobox.
 *  A field nobody types in (code made by the system, value the system works out, field locked by the stage) is still a
 *  field, shown disabled: quiet fill, muted text, no shadow; the reason goes in the note under it. */
export const FIELD_DISABLED = 'disabled:cursor-not-allowed disabled:border-border disabled:bg-muted disabled:text-muted-foreground disabled:shadow-none'

/** Trigger of the dropdowns that are not a native input (MultiSelect, Combobox), same size and outline as Select. */
export const FIELD_TRIGGER = 'flex h-10 w-full min-w-0 items-center justify-between gap-1.5 rounded-lg border border-input bg-card pr-2 pl-3 '
  + 'text-left text-value shadow-xs transition-colors outline-none focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring '
  + 'focus-visible:ring-offset-2 aria-invalid:border-destructive aria-invalid:ring-3 aria-invalid:ring-destructive/20 dark:bg-input/30 '
  + FIELD_DISABLED

/** Outline of a field that holds several controls (MultiSelect: chips with × and the trigger), same look as FIELD_TRIGGER. */
export const FIELD_BOX = 'w-full min-w-0 rounded-lg border border-input bg-card shadow-xs transition-colors focus-within:border-ring '
  + 'aria-invalid:border-destructive aria-invalid:ring-3 aria-invalid:ring-destructive/20 data-[disabled]:cursor-not-allowed '
  + 'data-[disabled]:border-border data-[disabled]:shadow-none dark:bg-input/30'

/** Placeholder of a code field before the record is saved (DR-44: codes are made by the system). */
export const CODE_PLACEHOLDER = 'Mã tự sinh sau khi lưu'

/** Look of a formatted Mô tả / Ghi chú (CR-015 mục 4), in the editor and when read: paragraphs, bullet and numbered lists. */
export const RICH_PROSE = '[&_p]:my-1 [&>:first-child]:mt-0 [&_ul]:my-1 [&_ul]:list-disc [&_ul]:pl-5 [&_ol]:my-1 [&_ol]:list-decimal [&_ol]:pl-5 [&_li]:my-0.5 [&_li>p]:my-0 [&_strong]:font-semibold'

/** Placeholder of người / thời gian tạo, cập nhật before the record is saved (CR-015 mục 3: written by the system). */
export const STAMP_PLACEHOLDER = 'Hệ thống tự ghi khi lưu'
