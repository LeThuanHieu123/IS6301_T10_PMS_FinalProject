import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { type Designation, setPmsEligible } from '@/data/org'
import { Switch } from '@/components/ui/switch'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

/** 7.1 tab Designation: HRMS catalogue, read only. The PMS eligible switch only shows where the backend allows it
 *  (allowed_actions 'set_pms_eligible', PM-40: Corporate HR). */
export default function DesignationTable({ rows }: { rows: Designation[] }) {
  const qc = useQueryClient()
  const toggle = async (d: Designation, on: boolean) => {
    const { error } = await setPmsEligible(d.designation_code, on ? 'Y' : 'N')
    if (error) return toast.error(errorText(error))
    toast.success(`${d.name_en}: PMS eligible = ${on ? 'Y' : 'N'} (goal sheet đã giao giữ nguyên; cờ chỉ áp dụng cho lần giao mục tiêu sau)`)
    qc.invalidateQueries({ queryKey: ['designations'] })
  }
  return (
    <Table>
      <TableHeader>
        <TableRow><TableHead>Mã</TableHead><TableHead>Chức danh</TableHead><TableHead>Department</TableHead><TableHead>Employee Category</TableHead><TableHead>PMS eligible</TableHead></TableRow>
      </TableHeader>
      <TableBody>
        {rows.map((d) => (
          <TableRow key={d.designation_code}>
            <TableCell className="font-mono text-xs">{d.designation_code}</TableCell>
            <TableCell><div>{d.name_en}</div><div className="text-xs text-muted-foreground">{d.name_vn}</div></TableCell>
            <TableCell>{d.dept_name}</TableCell>
            <TableCell>{d.employee_category}</TableCell>
            <TableCell>
              {d.allowed_actions.includes('set_pms_eligible')
                ? <div className="flex items-center gap-2"><Switch checked={d.pms_eligible === 'Y'} onCheckedChange={(on) => toggle(d, on)} aria-label={`PMS eligible ${d.name_en}`} /><span>{d.pms_eligible}</span></div>
                : d.pms_eligible}
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  )
}
