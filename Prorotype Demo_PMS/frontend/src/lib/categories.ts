// Employee Category of the designations (BR-31): the cards of 2.2 and the tabs of menu 3 (decision 0024 B3).
export const CATEGORIES = ['Academic', 'Non-Academic'] as const

/** Counts on rows that list their categories (a template may cover both groups; it is counted in both). */
export function categoryCounts<T>(rows: T[], of: (r: T) => string[]) {
  return { all: rows.length, Academic: rows.filter((r) => of(r).includes('Academic')).length,
    'Non-Academic': rows.filter((r) => of(r).includes('Non-Academic')).length }
}
