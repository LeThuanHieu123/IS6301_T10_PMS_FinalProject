// Badge colour of every status: the only place colours are defined (plan 3.7). Statuses come from statuses.yaml.
import { STATES, type Entity } from './status.generated'

type Tone = 'neutral' | 'info' | 'success' | 'warning' | 'danger' | 'violet'

const TONE: Record<string, Tone> = {
  Draft: 'neutral', New: 'info', Active: 'success', Inactive: 'neutral', Published: 'success', Revoked: 'warning',
  Applied: 'success', 'Waiting Approval': 'warning', Approved: 'success', Rejected: 'danger', Withdrawn: 'neutral',
  Locked: 'danger', Closed: 'neutral', Exception: 'danger', Assigned: 'info', 'Goal Submitted': 'info',
  'MY Self-Rated': 'warning', 'MY Manager-Rated': 'violet', 'MY Completed': 'success', 'YE Self-Missing': 'danger', 'YE Manager-Missing': 'danger', Normalized: 'info',
  'Đang bật': 'success', 'Đang tắt': 'neutral',            // a notification type of 8.4 (CR-024), not in statuses.yaml
}

/** What a status is called on screen (decision 0027 B2): the data, the API and statuses.yaml keep the original name, only the
 *  text changes. "Mid-Year Completed" keeps Mid-Year so it is never read as the whole year being done. */
export const STATUS_LABEL: Record<string, string> = {
  'MY Self-Rated': 'Self Rated', 'MY Manager-Rated': 'Manager Rated', 'MY Completed': 'Mid-Year Completed',
  'YE Self-Rated': 'Year-End Self Rated', 'YE Self-Missing': 'Year-End Self Missing',
  'YE Manager-Rated': 'Year-End Manager Rated', 'YE Manager-Missing': 'Year-End Manager Missing',   // INC-7a: no "YE" either
}
export const statusLabel = (status: string) => STATUS_LABEL[status] ?? status

// CR-008 (Q1 of CR-005): neutral is a fixed grey, not a theme colour, so status colours never follow the theme.
// "Done" is Tailwind green, not the Emerald brand colour, so a status never looks like the brand (CR008_1 Q2).
export const TONE_CLASS: Record<Tone, string> = {
  neutral: 'bg-zinc-100 text-zinc-700 dark:bg-zinc-800 dark:text-zinc-200',
  info: 'bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-200',
  success: 'bg-green-100 text-green-800 dark:bg-green-950 dark:text-green-200',
  warning: 'bg-amber-100 text-amber-900 dark:bg-amber-950 dark:text-amber-200',
  danger: 'bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-200',
  // decision 0027 B2: the step after Self Rated (amber, waits for the L1); contrast of the text 7.7 : 1 (dark 10.9 : 1), of the dot 4.9 : 1: AA
  violet: 'bg-violet-100 text-violet-800 dark:bg-violet-950 dark:text-violet-200',
}

/** Dot inside the badge (CR-008): the colour is never the only signal, the status text is always there. */
export const TONE_DOT: Record<Tone, string> = {
  neutral: 'bg-zinc-500', info: 'bg-blue-600', success: 'bg-green-600', warning: 'bg-amber-500', danger: 'bg-red-600', violet: 'bg-violet-600',
}

/** Colours of a notice bar (`NoticeBanner`, decision 0028 B7): the same meaning as the status colours (blue = information or a
 *  reminder, amber = a warning, red = an error or a block), and the one place where they are written. Text on its ground: 13.5 : 1 (info),
 *  14.5 : 1 (warning), 14.8 : 1 (danger); the icons 6.3, 4.9, 5.9 : 1 (measured on the running page by e2e/test_inc6_cr026_drawer.py, ≥ 4.5 : 1). */
export type NoticeTone = 'info' | 'warning' | 'danger'
export const NOTICE_CLASS: Record<NoticeTone, { box: string; icon: string }> = {
  info: { box: 'border-blue-200 bg-blue-50 text-blue-950 dark:border-blue-900 dark:bg-blue-950/60 dark:text-blue-50', icon: 'text-blue-700 dark:text-blue-300' },
  warning: { box: 'border-amber-300 bg-amber-50 text-amber-950 dark:border-amber-800 dark:bg-amber-950/60 dark:text-amber-50', icon: 'text-amber-700 dark:text-amber-300' },
  danger: { box: 'border-red-200 bg-red-50 text-red-950 dark:border-red-900 dark:bg-red-950/60 dark:text-red-50', icon: 'text-red-700 dark:text-red-300' },
}

/** Vacant L1 box on the org chart (BR-30.1): warning tone with a dashed border. */
export const VACANCY_CLASS = {
  card: 'border-dashed border-amber-500 bg-amber-50 dark:bg-amber-950',
  icon: TONE_CLASS.warning,
  text: 'text-amber-900 dark:text-amber-200',
}

/** Tone of a status of an entity of statuses.yaml; an unknown status shows as danger so it gets noticed. */
export function statusTone(entity: Entity, status: string): Tone {
  const known = (STATES[entity] as readonly string[]).includes(status)
  return known ? TONE[status] ?? 'info' : 'danger'
}

/** Status that is not in statuses.yaml (e.g. Employee Active / Inactive, data from HRMS). */
export function plainStatusTone(status: string): Tone {
  return TONE[status] ?? 'info'
}

/** Level card off the guideline on the Bảng chuẩn hóa (BR-27.1, INC-8; CR-033 B9: same card, stronger): the warning tone of
 *  the notice bar, a thick amber frame on a light amber ground and the word "Lệch" in bold with an icon (colour is never the
 *  only sign). */
export const OFF_GUIDELINE = {
  card: 'border-2 border-amber-600 bg-amber-50 dark:border-amber-500 dark:bg-amber-950/50',
  text: `font-semibold ${NOTICE_CLASS.warning.icon}`,
}
