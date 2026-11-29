import { useNavigate } from 'react-router'
import { type LucideIcon, Copy, Eye, Lock, LockOpen, MoreVertical, Pencil, Play, Power, Send, Trash2, Undo2 } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuSeparator, DropdownMenuTrigger } from '@/components/ui/dropdown-menu'

export type RowAction = { key: string; label: string; onClick: () => void; tone?: 'default' | 'destructive'; icon?: LucideIcon }

/** Icon of each usual action key, so callers only name the action (words: standard section 11). */
const ICON: Record<string, LucideIcon> = {
  view: Eye, edit: Pencil, clone: Copy, delete: Trash2, activate: Play, inactivate: Power, lock: Lock, unlock: LockOpen,
  publish: Send, revoke: Undo2,
}

type Props = { actions: RowAction[]; label: string; detail?: string; note?: string }

/** The one row button of every list, card and detail header (CR-013, standard section 6): a ⋮ that opens a menu of
 *  words with icons. `detail` adds "Xem chi tiết" first; red actions (Xóa) come last after a line. The caller passes
 *  only what the backend allows (allowed_actions); `note` says why there is nothing to do (a line in the menu).
 *  Nothing to show and no note: an empty cell. `label` names the row for screen readers. */
export default function RowActions({ actions, label, detail, note }: Props) {
  const navigate = useNavigate()
  const all: RowAction[] = [...(detail ? [{ key: 'view', label: 'Xem chi tiết', onClick: () => navigate(detail) }] : []), ...actions]
  if (all.length === 0 && !note) return null
  const plain = all.filter((a) => a.tone !== 'destructive')
  const red = all.filter((a) => a.tone === 'destructive')
  const item = (a: RowAction) => {
    const Icon = a.icon ?? ICON[a.key]
    return (
      <DropdownMenuItem key={a.key} variant={a.tone === 'destructive' ? 'destructive' : 'default'} onSelect={a.onClick}>
        {Icon && <Icon className="size-4" aria-hidden />}{a.label}
      </DropdownMenuItem>
    )
  }
  return (
    <div className="flex justify-center">
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button size="icon-sm" variant="ghost" aria-label={`Thao tác: ${label}`} title="Thao tác"><MoreVertical className="size-4" /></Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end" className="min-w-48">
          {plain.map(item)}
          {plain.length > 0 && red.length > 0 && <DropdownMenuSeparator />}
          {red.map(item)}
          {all.length === 0 && note && <p className="max-w-60 px-2 py-1.5 text-xs text-muted-foreground">{note}</p>}
        </DropdownMenuContent>
      </DropdownMenu>
    </div>
  )
}
