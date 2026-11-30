// The 12 dates of an Appraisal Cycle in time order, grouped by stage (Data_Dictionary; sheet Appraisal_Cycle C).
// Labels only; every date rule (order, lock date BR-39.3, what is editable) is checked by the backend.
export type DateField =
  | 'start_date' | 'goal_deadline' | 'my_start_date' | 'my_self_due' | 'my_l1_due' | 'my_close_date'
  | 'ye_start_date' | 'ye_self_due' | 'ye_l1_due' | 'norm_start' | 'publish_start' | 'end_date'

export type Milestone = { field: DateField; label: string; stage: string; moves?: string }

export const MILESTONES: Milestone[] = [
  { field: 'start_date', label: 'Bắt đầu chu kỳ', stage: 'Thiết lập' },
  { field: 'goal_deadline', label: 'Hạn nộp mục tiêu (để nhắc)', stage: 'Giao mục tiêu' },
  { field: 'my_start_date', label: 'Mở Mid-Year', stage: 'Mid-Year', moves: 'Chu kỳ sang Mid-Year' },
  { field: 'my_self_due', label: 'Hạn tự đánh giá Mid-Year (để nhắc)', stage: 'Mid-Year' },
  { field: 'my_l1_due', label: 'Hạn L1 đánh giá Mid-Year (để nhắc)', stage: 'Mid-Year' },
  { field: 'my_close_date', label: 'Đóng Mid-Year (hết ngày)', stage: 'Mid-Year' },
  { field: 'ye_start_date', label: 'Mở Year-End, khóa comment Mid-Year', stage: 'Year-End', moves: 'Chu kỳ sang Year-End' },
  { field: 'ye_self_due', label: 'Hạn tự đánh giá Year-End', stage: 'Year-End' },
  { field: 'ye_l1_due', label: 'Hạn L1 đánh giá Year-End', stage: 'Year-End' },
  { field: 'norm_start', label: 'Mở chuẩn hóa, báo Corporate HR', stage: 'Chuẩn hóa và công bố', moves: 'Chu kỳ sang Normalization' },
  { field: 'publish_start', label: 'Mở công bố', stage: 'Chuẩn hóa và công bố' },
  { field: 'end_date', label: 'Kết thúc chu kỳ', stage: 'Chuẩn hóa và công bố' },
]
