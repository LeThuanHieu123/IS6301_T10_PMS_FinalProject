import type { Level } from '@/data/templates'
import { effectiveText, rangeText } from '@/lib/rubric'
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from '@/components/ui/table'

type Props = { rubric: Level[]; progressType: string; unit?: string | null; plain?: boolean }

/** The 10 levels of one rubric (of a KPI line, or the rubric chung of the template in %), read only (docx 6.3): level
 *  and points, Enable Rating, the range typed (from is included, to is not) and the range it really covers after levels
 *  that are off (BR-09.1), description. A level no longer at its default says so, for Reset To Default by part (BR-07.1);
 *  `plain` hides those notes (the goal sheet of an employee, INC-5: they speak about editing the template). */
export default function RubricGrid({ rubric, progressType, unit, plain = false }: Props) {
  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead className="w-28">Mức</TableHead><TableHead className="w-24">Enable Rating</TableHead>
          <TableHead className="w-56">Achievement range</TableHead><TableHead>Description</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {rubric.map((lv) => (
          <TableRow key={lv.level_code} className="align-top">
            <TableCell className="whitespace-normal">
              <span className="font-semibold">{lv.level_code}</span> <span className="text-muted-foreground tabular-nums">· {lv.points} điểm</span>
              <div className="text-xs text-muted-foreground">{lv.label}</div>
            </TableCell>
            <TableCell className={lv.enabled === 'Y' ? '' : 'font-medium text-destructive'}>{lv.enabled === 'Y' ? 'On' : 'Off'}</TableCell>
            <TableCell className="whitespace-normal">
              <div className={lv.merged_into ? 'text-muted-foreground line-through' : ''}>{rangeText(lv.range_from ?? null, lv.range_to ?? null, progressType, unit)}</div>
              {(lv.merged_into || lv.absorbs.length > 0) && (
                <div className="mt-0.5 text-xs font-medium">{lv.merged_into ? effectiveText(lv, progressType, unit) : `Gồm cả range của ${lv.absorbs.join(', ')}: ${effectiveText(lv, progressType, unit)}`}</div>
              )}
              {!plain && lv.is_default_range === 'N' && <div className="mt-0.5 text-xs text-muted-foreground">Range đã sửa</div>}
            </TableCell>
            <TableCell className="whitespace-normal">
              {lv.description}
              {!plain && lv.is_default_desc === 'N' && <div className="mt-0.5 text-xs text-muted-foreground">Description đã sửa</div>}
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  )
}
