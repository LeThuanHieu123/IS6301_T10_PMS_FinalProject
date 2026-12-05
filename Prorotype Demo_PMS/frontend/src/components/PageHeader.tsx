import { Fragment, type ReactNode } from 'react'
import BackButton from '@/components/BackButton'

type Props = {
  title: string
  description?: ReactNode
  count?: ReactNode
  badge?: ReactNode
  actions?: ReactNode
  back?: string              // detail page: ← before the title, back to the page before (this list when opened from a link)
  meta?: ReactNode[]         // detail page: one line under the title, e.g. code | Version 1 | Cập nhật lần cuối … (CR-015 mục 5)
}

/** Title block that starts every screen (CR-008, docs/design/06_UI_Standard.md section 6):
 *  menu name, an optional count chip ("78 người", solid Emerald, white text 5.5 : 1), an optional status badge,
 *  one line on the data source / scope, main actions on the right. A detail page has ← and the meta line instead of a
 *  breadcrumb, like the sample UI. The title keeps at least 18rem: on a narrow screen (375 px) the actions go under it and
 *  wrap inside the width, never squeezing the title or scrolling the page sideways (decision 0031 F3). */
export default function PageHeader({ title, description, count, badge, actions, back, meta }: Props) {
  const shown = (meta ?? []).filter((m) => m !== null && m !== undefined && m !== false && m !== '')
  return (
    <div className="flex flex-wrap items-start gap-x-6 gap-y-3">
      <div className="flex min-w-0 grow basis-72 items-start gap-2">
        {back && <BackButton fallback={back} />}
        <div className="min-w-0 flex-1 space-y-1">
          <div className="flex min-h-10 flex-wrap items-center gap-2.5">
            <h1 className="text-2xl font-bold tracking-tight">{title}</h1>
            {count !== undefined && count !== null && (
              <span className="inline-flex h-6 items-center rounded-full bg-brand px-2.5 text-xs font-semibold text-white tabular-nums">{count}</span>
            )}
            {badge}
          </div>
          {shown.length > 0 && (
            <p className="text-sm text-muted-foreground">
              {shown.map((m, i) => <Fragment key={i}>{i > 0 && <>{' '}<span aria-hidden className="px-1 text-border">|</span>{' '}</>}{m}</Fragment>)}
            </p>
          )}
          {description && <p className="max-w-3xl text-sm text-muted-foreground">{description}</p>}
        </div>
      </div>
      {actions && <div className="flex max-w-full shrink-0 flex-wrap items-center gap-2">{actions}</div>}
    </div>
  )
}
