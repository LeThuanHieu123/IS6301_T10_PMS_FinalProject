import PageHeader from '@/components/PageHeader'
import FilterBar from '@/components/ds/FilterBar'
import SearchBox from '@/components/ds/SearchBox'
import StatusBadge from '@/components/StatusBadge'
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'

/** Low-fi wireframe of the 4 page templates (design 03). Placeholder text only; no business data. */
export default function Layouts() {
  return (
    <div className="space-y-6">
      <PageHeader title="4 khuôn trang (wireframe)" description="Mọi màn hình nghiệp vụ dùng một trong 4 khuôn này (chuẩn UI, docs/design/06_UI_Standard.md mục 6). Chữ trong khung chỉ là nhãn mẫu." />
      <Card>
        <CardHeader><CardTitle>L · Danh sách có bộ lọc</CardTitle></CardHeader>
        <CardContent className="space-y-3">
          <FilterBar search={<SearchBox value="" onChange={() => {}} label="Tìm (mẫu)" placeholder="Tìm…" />}
            fields={[{ key: 'a', label: 'Trường lọc 1', value: '', onChange: () => {}, options: [{ value: '', label: 'Tất cả' }] }]}
            aside={<Button>Hành động</Button>} />
          <Table>
            <TableHeader><TableRow><TableHead>Mã</TableHead><TableHead>Tên</TableHead><TableHead>Status</TableHead><TableHead className="text-right">Hành động theo dòng</TableHead></TableRow></TableHeader>
            <TableBody>
              {[1, 2, 3].map((i) => (
                <TableRow key={i}><TableCell className="font-mono text-xs text-muted-foreground">MÃ-{i}</TableCell><TableCell>Dòng mẫu {i}</TableCell><TableCell><StatusBadge status="Active" /></TableCell><TableCell className="text-right"><Button size="sm" variant="ghost">Mở</Button></TableCell></TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
      <Card>
        <CardHeader><CardTitle>T · Chi tiết theo tab</CardTitle></CardHeader>
        <CardContent>
          <Tabs defaultValue="a">
            <TabsList><TabsTrigger value="a">Tab 1</TabsTrigger><TabsTrigger value="b">Tab 2</TabsTrigger><TabsTrigger value="c">History</TabsTrigger></TabsList>
            <TabsContent value="a" className="pt-3 text-sm text-muted-foreground">Thông tin chính, các nút chỉ hiện theo allowed_actions từ backend.</TabsContent>
            <TabsContent value="b" className="pt-3 text-sm text-muted-foreground">Nội dung tab 2.</TabsContent>
            <TabsContent value="c" className="pt-3 text-sm text-muted-foreground">Lịch sử: ai, lúc nào (ngày hệ thống), New / Old.</TabsContent>
          </Tabs>
        </CardContent>
      </Card>
      <Card>
        <CardHeader><CardTitle>B · Board</CardTitle></CardHeader>
        <CardContent className="grid grid-cols-2 md:grid-cols-5 gap-2">
          {['Cột 1', 'Cột 2', 'Cột 3', 'Cột 4', 'Cột 5'].map((c) => (
            <div key={c} className="rounded-md border p-2 space-y-2"><div className="text-xs font-semibold">{c}</div><div className="h-10 rounded bg-muted" /><div className="h-10 rounded bg-muted" /></div>
          ))}
        </CardContent>
      </Card>
      <Card>
        <CardHeader><CardTitle>D · Dashboard</CardTitle></CardHeader>
        <CardContent className="grid gap-3 md:grid-cols-4">
          {['Thẻ số liệu', 'Thẻ số liệu', 'Việc cần làm', 'Biểu đồ'].map((c, i) => (
            <div key={i} className="rounded-md border p-4"><div className="text-xs text-muted-foreground">{c}</div><div className="mt-2 h-8 rounded bg-muted" /></div>
          ))}
        </CardContent>
      </Card>
    </div>
  )
}
