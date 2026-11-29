import { useEffect } from 'react'
import { EditorContent, useEditor, useEditorState } from '@tiptap/react'
import StarterKit from '@tiptap/starter-kit'
import { Bold, Italic, List, ListOrdered, Underline } from 'lucide-react'
import { FOCUS_RING } from '@/lib/focus'
import { RICH_PROSE } from '@/lib/field'
import { plainText } from '@/lib/richText'

type Props = {
  id: string
  value: string | null | undefined
  onChange: (html: string) => void
  max: number                                  // letters, like the backend (app.core.rich_text)
  disabled?: boolean
  'aria-invalid'?: boolean
  'aria-describedby'?: string
}

// only what the backend keeps: paragraphs, line breaks, bold, italic, underline, bullet and numbered lists
const KIT = StarterKit.configure({ heading: false, blockquote: false, code: false, codeBlock: false, horizontalRule: false, link: false, strike: false })

/** Mô tả / Ghi chú có định dạng (CR-015 mục 4): toolbar Đậm, Nghiêng, Gạch chân, Danh sách chấm, Danh sách số; the
 *  limit counted bottom right in letters ("12 / 1000", red when over). Same outline and size as every field (standard
 *  section 9). Sends '' when only empty paragraphs are left. */
export default function RichTextEditor({ id, value, onChange, max, disabled, ...aria }: Props) {
  const editor = useEditor({
    extensions: [KIT],
    content: value || '',
    editable: !disabled,
    immediatelyRender: true,
    shouldRerenderOnTransaction: false,
    editorProps: {
      attributes: {
        id, role: 'textbox', 'aria-multiline': 'true', 'aria-labelledby': `${id}-label`, 'aria-invalid': aria['aria-invalid'] ? 'true' : 'false',
        ...(aria['aria-describedby'] ? { 'aria-describedby': aria['aria-describedby'] } : {}),
        class: `min-h-24 px-3 pt-2 pb-6 text-value outline-none ${RICH_PROSE}`,
      },
    },
    onUpdate: ({ editor: e }) => onChange(e.isEmpty ? '' : e.getHTML()),
  })
  const on = useEditorState({
    editor,
    selector: ({ editor: e }) => ({ bold: e.isActive('bold'), italic: e.isActive('italic'), underline: e.isActive('underline'),
      bullet: e.isActive('bulletList'), ordered: e.isActive('orderedList') }),
  })
  useEffect(() => {      // the form was reset or loaded: show its value
    if (editor && !editor.isFocused && (value || '') !== (editor.isEmpty ? '' : editor.getHTML())) editor.commands.setContent(value || '', { emitUpdate: false })
  }, [editor, value])
  useEffect(() => { editor?.setEditable(!disabled) }, [editor, disabled])
  const n = plainText(value).length
  const tools = [
    { key: 'bold', label: 'Đậm (Ctrl+B)', Icon: Bold, run: () => editor.chain().focus().toggleBold().run() },
    { key: 'italic', label: 'Nghiêng (Ctrl+I)', Icon: Italic, run: () => editor.chain().focus().toggleItalic().run() },
    { key: 'underline', label: 'Gạch chân (Ctrl+U)', Icon: Underline, run: () => editor.chain().focus().toggleUnderline().run() },
    { key: 'bullet', label: 'Danh sách chấm', Icon: List, run: () => editor.chain().focus().toggleBulletList().run() },
    { key: 'ordered', label: 'Danh sách số', Icon: ListOrdered, run: () => editor.chain().focus().toggleOrderedList().run() },
  ] as const
  return (
    <div data-disabled={disabled ? '' : undefined} aria-invalid={aria['aria-invalid']}
      className={`rounded-lg border border-input bg-card shadow-xs transition-colors focus-within:border-ring focus-within:ring-2 focus-within:ring-ring focus-within:ring-offset-2 aria-invalid:border-destructive data-[disabled]:bg-muted data-[disabled]:text-muted-foreground dark:bg-input/30`}>
      <div role="toolbar" aria-label="Định dạng" aria-controls={id} className="flex items-center gap-0.5 border-b px-1.5 py-1">
        {tools.map(({ key, label, Icon, run }) => (
          <button key={key} type="button" title={label} aria-label={label} aria-pressed={!!on?.[key]} disabled={disabled}
            onMouseDown={(e) => e.preventDefault()} onClick={run}
            className={`inline-grid size-8 place-items-center rounded-md text-muted-foreground transition-colors hover:bg-accent hover:text-foreground disabled:pointer-events-none disabled:opacity-50 aria-pressed:bg-primary/10 aria-pressed:text-primary ${FOCUS_RING}`}>
            <Icon className="size-4" aria-hidden />
          </button>
        ))}
      </div>
      <div className="relative">
        <EditorContent editor={editor} className="[&_.ProseMirror]:outline-none" />
        <span aria-hidden className={`pointer-events-none absolute right-3 bottom-1.5 text-xs tabular-nums ${n > max ? 'font-semibold text-destructive' : 'text-muted-foreground'}`}>{n} / {max}</span>
      </div>
    </div>
  )
}
