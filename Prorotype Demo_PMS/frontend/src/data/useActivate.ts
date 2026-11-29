// Activate a cycle from the list or the detail page (Draft -> Active, BR-35.5), with the same messages in both places.
import { useState } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { toast } from 'sonner'
import { errorText } from '@/data/api'
import { activateCycle } from '@/data/cycles'

/** `refused` keeps the backend's reason (e.g. no Active policy for C01 in 2028, Corporate HR told) to show inline. */
export function useActivate() {
  const qc = useQueryClient()
  const [refused, setRefused] = useState<string | null>(null)
  const activate = async (id: number, label: string) => {
    const { data, error } = await activateCycle(id)
    if (error) {
      setRefused(errorText(error))
      toast.error(errorText(error))
    } else {
      setRefused(null)
      toast.success(`Đã kích hoạt ${label}: chốt ${data?.policy_code}`)
      data?.warnings.forEach((w) => toast.warning(w))
    }
    ;['cycles', 'cycle', 'cycle-history', 'policies', 'policy'].forEach((k) => qc.invalidateQueries({ queryKey: [k] }))
  }
  return { activate, refused, clear: () => setRefused(null) }
}
