import { useMemo, useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search } from 'lucide-react'
import { api, errorText } from '@/data/api'
import { useAuth } from '@/data/auth'
import { fold } from '@/lib/format'
import PersonCell from '@/components/ds/PersonCell'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { ScrollArea } from '@/components/ui/scroll-area'
import BrandMark from '@/components/BrandMark'

/** Sign-in (CR-008 layout): brand panel on the left, demo accounts + form on the right.
 *  Only active accounts of active employees can sign in; the backend says why not (BR-30.2). */
export default function Login() {
  const { signIn } = useAuth()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [filter, setFilter] = useState('')
  const [error, setError] = useState('')
  const accounts = useQuery({
    queryKey: ['demo-accounts'],
    queryFn: async () => {
      const { data, error } = await api.GET('/api/demo/accounts')
      if (!data) throw error ?? new Error('Không tải được danh sách tài khoản')
      return data
    },
  })
  const shown = useMemo(() => {
    const f = fold(filter.trim())
    return (accounts.data ?? []).filter((a) => !f || fold(`${a.full_name} ${a.emp_code} ${a.org_code} ${a.designation}`).includes(f))
  }, [accounts.data, filter])

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    const { data, error } = await api.POST('/api/auth/login', { body: { username, password } })
    if (error || !data) return setError(errorText(error))
    await signIn(data.token)
  }

  return (
    <div className="grid min-h-screen bg-background lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]">
      <aside className="hidden flex-col justify-between bg-ink p-10 text-white lg:flex">
        <div className="flex items-center gap-3">
          <BrandMark className="size-14" />
          <div className="leading-tight">
            <div className="font-semibold text-white">PMS</div>
            <div className="text-sm text-ink-muted">VietGrowth Group</div>
          </div>
        </div>
        <div className="max-w-md space-y-4">
          <div className="h-1 w-12 rounded-full bg-primary" aria-hidden />
          <div className="text-3xl leading-tight font-bold tracking-tight text-white">Performance Management System</div>
          <p className="text-ink-muted">Đặt mục tiêu, đánh giá giữa năm và cuối năm, chuẩn hóa điểm cho toàn tập đoàn.</p>
        </div>
        <p className="text-xs text-ink-muted">Bản prototype demo · dữ liệu mẫu, không phải dữ liệu thật.</p>
      </aside>

      <main className="flex items-center justify-center p-6">
        <div className="w-full max-w-3xl space-y-5">
          <div className="space-y-1">
            <h1 className="text-2xl font-bold tracking-tight">Đăng nhập</h1>
            <p className="text-sm text-muted-foreground">Chọn một trong {accounts.data?.length ?? '…'} tài khoản demo, nhập mật khẩu demo chung (trong file cấu hình backend/.env).</p>
          </div>
          <div className="grid gap-6 rounded-xl border bg-card p-5 shadow-xs md:grid-cols-[minmax(0,7fr)_minmax(0,5fr)]">
            <div className="space-y-2">
              <div className="relative">
                <Search className="pointer-events-none absolute top-2.5 left-3 size-4 text-muted-foreground" />
                <Input className="pl-9" placeholder="Tìm theo tên, mã, campus, chức danh" value={filter} onChange={(e) => setFilter(e.target.value)} />
              </div>
              {accounts.isError && <p className="text-sm text-destructive">Không tải được danh sách tài khoản: {errorText(accounts.error)}</p>}
              <ScrollArea className="h-80 rounded-lg border">
                <ul className="divide-y">
                  {shown.map((a) => (
                    <li key={a.username}>
                      <button type="button" onClick={() => setUsername(a.username)}
                        className={`flex w-full items-center gap-3 px-3 py-2 text-left transition-colors hover:bg-accent ${username === a.username ? 'bg-primary/10' : ''}`}>
                        <PersonCell name={a.full_name} sub={`${a.emp_code} · ${a.org_code} · ${a.designation}${a.status !== 'Active' ? ' · Locked' : ''}`} />
                      </button>
                    </li>
                  ))}
                </ul>
              </ScrollArea>
            </div>
            <form onSubmit={submit} className="flex flex-col gap-4">
              <div className="space-y-1.5">
                <Label htmlFor="u">Tài khoản</Label>
                <Input id="u" value={username} onChange={(e) => setUsername(e.target.value)} placeholder="email công việc" />
              </div>
              <div className="space-y-1.5">
                <Label htmlFor="p">Mật khẩu demo</Label>
                <Input id="p" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
              </div>
              {error && <p className="text-sm text-destructive">{error}</p>}
              <Button type="submit" className="w-full" disabled={!username || !password}>Đăng nhập</Button>
              <p className="text-xs text-muted-foreground">Nhân viên không có tài khoản và tài khoản bị khóa không đăng nhập được (BR-30.2).</p>
            </form>
          </div>
        </div>
      </main>
    </div>
  )
}
