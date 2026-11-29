import { useEffect, useState } from 'react'

/** Colour swatches of the design-system page. Values are read from the CSS variables at run time, so this page can
 *  never disagree with index.css (no colour code is written in a component). */
const BRAND = [
  { name: 'Rose', variable: '--brand-rose', cls: 'bg-primary', role: 'Primary: nút chính, đường dẫn, menu / tab / chip đang chọn, focus' },
  { name: 'Emerald', variable: '--brand-emerald', cls: 'bg-brand', role: 'Secondary: ô logo, số đếm cạnh tiêu đề, điểm nhấn thương hiệu' },
  { name: 'Indigo', variable: '--brand-indigo', cls: 'bg-tertiary', role: 'Tertiary: biểu đồ, thẻ số liệu' },
  { name: 'Mực', variable: '--brand-ink', cls: 'bg-ink', role: 'Sắc đậm nhất của Indigo: chữ, khối trái trang đăng nhập' },
]
const NEUTRAL = [
  { name: 'Nền trang', variable: '--background', cls: 'bg-background' },
  { name: 'Thẻ, bảng', variable: '--card', cls: 'bg-card' },
  { name: 'Nền phụ', variable: '--muted', cls: 'bg-muted' },
  { name: 'Đường kẻ', variable: '--border', cls: 'bg-border' },
  { name: 'Viền ô nhập', variable: '--input', cls: 'bg-input' },
  { name: 'Chữ phụ', variable: '--muted-foreground', cls: 'bg-muted-foreground' },
]

function useCssVars(names: string[]) {
  const [v, setV] = useState<Record<string, string>>({})
  useEffect(() => {
    const s = getComputedStyle(document.documentElement)
    setV(Object.fromEntries(names.map((n) => [n, s.getPropertyValue(n).trim().toUpperCase()])))
  }, [names])
  return v
}
const ALL_VARS = [...BRAND, ...NEUTRAL].map((c) => c.variable)

export default function TokenSwatches() {
  const v = useCssVars(ALL_VARS)
  return (
    <div className="space-y-4">
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {BRAND.map((c) => (
          <div key={c.name} className="overflow-hidden rounded-xl border bg-card shadow-xs">
            <div className={`h-16 ${c.cls}`} />
            <div className="space-y-0.5 p-3">
              <div className="flex items-baseline justify-between gap-2"><span className="font-semibold">{c.name}</span><code className="text-xs text-muted-foreground">{v[c.variable]}</code></div>
              <p className="text-xs text-muted-foreground">{c.role}</p>
            </div>
          </div>
        ))}
      </div>
      <div className="grid gap-3 sm:grid-cols-3 xl:grid-cols-6">
        {NEUTRAL.map((c) => (
          <div key={c.name} className="overflow-hidden rounded-lg border bg-card">
            <div className={`h-8 border-b ${c.cls}`} />
            <div className="p-2 text-xs"><div className="font-medium">{c.name}</div><code className="text-muted-foreground">{v[c.variable]}</code></div>
          </div>
        ))}
      </div>
    </div>
  )
}
