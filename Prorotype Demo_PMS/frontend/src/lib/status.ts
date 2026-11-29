// Badge colour of every status: the only place colours are defined (plan 3.7). Statuses come from statuses.yaml.
import { STATES, type Entity } from './status.generated'

type Tone = 'neutral' | 'info' | 'success' | 'warning' | 'danger'

const TONE: Record<string, Tone> = {
  Draft: 'neutral', New: 'info', Active: 'success', Inactive: 'neutral', Published: 'success', Revoked: 'warning',
  Applied: 'success', 'Waiting Approval': 'warning', Approved: 'success', Rejected: 'danger', Withdrawn: 'neutral',
  Locked: 'danger', Closed: 'neutral', Exception: 'danger', Assigned: 'info', 'Goal Submitted': 'info',
  'MY Completed': 'success', 'YE Self-Missing': 'danger', 'YE Manager-Missing': 'danger', Normalized: 'info',
  'Đang bật': 'success', 'Đang tắt': 'neutral',            // a notification type of 8.4 (CR-024), not in statuses.yaml
}

// CR-008 (Q1 of CR-005): neutral is a fixed grey, not a theme colour, so status colours never follow the theme.
// "Done" is Tailwind green, not the Emerald brand colour, so a status never looks like the brand (CR008_1 Q2).
export const TONE_CLASS: Record<Tone, string> = {
  neutral: 'bg-zinc-100 text-zinc-700 dark:bg-zinc-800 dark:text-zinc-200',
  info: 'bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-200',
  success: 'bg-green-100 text-green-800 dark:bg-green-950 dark:text-green-200',
  warning: 'bg-amber-100 text-amber-900 dark:bg-amber-950 dark:text-amber-200',
  danger: 'bg-red-100 text-red-800 dark:bg-red-950 dark:text-red-200',
}

/** Dot inside the badge (CR-008): the colour is never the only signal, the status text is always there. */
export const TONE_DOT: Record<Tone, string> = {
  neutral: 'bg-zinc-500', info: 'bg-blue-600', success: 'bg-green-600', warning: 'bg-amber-500', danger: 'bg-red-600',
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
