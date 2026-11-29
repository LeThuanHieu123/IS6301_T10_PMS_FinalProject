import type { RoleScopes as Data } from '@/data/access'
import { Badge } from '@/components/ui/badge'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

/** 8.3 "phạm vi dữ liệu của từng role" + account hierarchy (docx 3.6). Fixed in the system, read only. */
export default function RoleScopes({ data }: { data: Data }) {
  return (
    <div className="space-y-6">
      <div>
        <h3 className="mb-2 font-medium">Sơ đồ phân cấp tài khoản (docx 3.6)</h3>
        <p className="mb-3 text-xs text-muted-foreground">Role khác chức danh: chức danh nằm trên hồ sơ Employee (HRMS), role nằm trên User Account. Phạm vi thu hẹp dần từ trên xuống.</p>
        <div className="flex flex-col items-start gap-0">
          {data.roles.map((r, i) => (
            <div key={r.code} style={{ marginLeft: i * 28 }} className="relative">
              {i > 0 && <div className="absolute -left-4 -top-2 h-6 w-4 border-b border-l" />}
              <div className="mb-2 max-w-xl rounded-lg border bg-card p-3">
                <div className="flex items-center gap-2">
                  <span className="font-medium">{r.name}</span>
                  <Badge variant={r.assigned === 'manual' ? 'default' : 'secondary'}>{r.assigned === 'manual' ? 'Gán tay ở 8.3' : 'Hệ thống tự gán'}</Badge>
                </div>
                <div className="text-sm">Phạm vi: {r.scope}</div>
                <div className="text-xs text-muted-foreground">{r.how}</div>
              </div>
            </div>
          ))}
        </div>
      </div>
      <div>
        <h3 className="mb-2 font-medium">Ma trận quyền (Role_Permission)</h3>
        <p className="mb-2 text-xs text-muted-foreground">C tạo, R xem, U sửa, A duyệt, X thực hiện / phạm vi: all, campus, team, self.</p>
        <Table>
          <TableHeader>
            <TableRow><TableHead>Mã</TableHead><TableHead>Chức năng</TableHead><TableHead>Corporate HR</TableHead><TableHead>Campus HR</TableHead><TableHead>L1</TableHead><TableHead>Employee</TableHead></TableRow>
          </TableHeader>
          <TableBody>
            {data.permissions.map((p) => (
              <TableRow key={p.id}>
                <TableCell className="font-mono text-xs">{p.id}</TableCell>
                <TableCell className="max-w-xs whitespace-normal text-xs">{p.key}{p.system ? ' · hệ thống tự làm' : ''}</TableCell>
                {(['CHR', 'CAHR', 'L1', 'EMP'] as const).map((r) => <TableCell key={r} className="max-w-[12rem] whitespace-normal text-xs">{p.cells[r] || '—'}</TableCell>)}
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>
    </div>
  )
}
