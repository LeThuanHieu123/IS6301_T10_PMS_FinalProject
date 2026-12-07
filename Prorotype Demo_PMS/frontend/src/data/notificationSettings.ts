// Menu 8.4 Notification: the 23 types of docs/design/05 (PM-38, DR-33 v29). Every role reads; only Corporate HR edits (can_edit, CR-024).
import { useQuery } from '@tanstack/react-query'
import { api, unwrap } from '@/data/api'
import type { components } from '@/data/schema'

export type NotificationSetting = components['schemas']['SettingOut']

export const useNotificationSettings = () =>
  useQuery({ queryKey: ['notification-settings'], queryFn: () => unwrap(api.GET('/api/notification-settings')) })

export const saveNotificationSetting = (code: string, body: { enabled: boolean; template: string; offset_days?: number[] | null }) =>
  api.PUT('/api/notification-settings/{event_code}', { params: { path: { event_code: code } }, body })
