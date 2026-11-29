import { useQuery, useQueryClient } from '@tanstack/react-query'
import { Bell } from 'lucide-react'
import { toast } from 'sonner'
import { api, errorText } from '@/data/api'
import { fmt } from '@/lib/format'
import { Button } from '@/components/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuLabel, DropdownMenuSeparator, DropdownMenuTrigger } from '@/components/ui/dropdown-menu'

/** Bell of the top bar: the 10 latest in-app notifications; a click marks one read. */
export default function Bellbox() {
  const qc = useQueryClient()
  const { data = [] } = useQuery({ queryKey: ['notifications'], queryFn: async () => (await api.GET('/api/notifications')).data ?? [] })
  const unread = data.filter((n) => !n.read).length
  const read = async (id: number) => {
    const { error } = await api.POST('/api/notifications/{notification_id}/read', { params: { path: { notification_id: id } } })
    if (error) toast.error(errorText(error))
    qc.invalidateQueries({ queryKey: ['notifications'] })
  }
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="icon" className="relative" aria-label="Thông báo">
          <Bell className="size-5" />
          {unread > 0 && <span className="absolute -top-0.5 -right-0.5 rounded-full bg-primary px-1 text-xs leading-4 text-primary-foreground">{unread}</span>}
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="w-80">
        <DropdownMenuLabel>Thông báo</DropdownMenuLabel>
        <DropdownMenuSeparator />
        {data.length === 0 && <div className="px-2 py-3 text-sm text-muted-foreground">Chưa có thông báo</div>}
        {data.slice(0, 10).map((n) => (
          <DropdownMenuItem key={n.id} onClick={() => read(n.id)} className="flex flex-col items-start">
            <span className={n.read ? 'text-muted-foreground' : 'font-medium'}>{n.title}</span>
            <span className="text-xs text-muted-foreground">{fmt(n.biz_date)}</span>
          </DropdownMenuItem>
        ))}
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
