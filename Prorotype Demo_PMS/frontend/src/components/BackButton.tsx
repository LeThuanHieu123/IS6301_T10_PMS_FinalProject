import { ArrowLeft } from 'lucide-react'
import { useNavigate } from 'react-router'
import { Button } from '@/components/ui/button'

/** ← before the title of a detail page (CR-015 mục 5, like the sample UI): back to the page opened just before (template →
 *  KPI → ← = the template); opened straight from a link: the list of the menu (`fallback`). */
export default function BackButton({ fallback, label = 'Quay lại' }: { fallback: string; label?: string }) {
  const navigate = useNavigate()
  const back = () => ((window.history.state as { idx?: number } | null)?.idx ? navigate(-1) : navigate(fallback))
  return (
    <Button variant="ghost" size="icon-lg" aria-label={label} title={label} onClick={back} className="-ml-2 shrink-0">
      <ArrowLeft className="size-5" />
    </Button>
  )
}
