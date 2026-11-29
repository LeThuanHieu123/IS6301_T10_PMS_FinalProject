import { useCallback, useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import { Maximize2, ZoomIn, ZoomOut } from 'lucide-react'
import { Button } from '@/components/ui/button'

type View = { x: number; y: number; z: number }

const MIN = 0.3
const MAX = 1.6
const STEP = 1.2
const AUTO_MIN = 0.75   // automatic fit never goes below this, so cards stay readable; the fit button may
const clamp = (z: number) => Math.min(MAX, Math.max(MIN, z))

/** Pan and zoom frame of the org charts (CR-002): drag to move, buttons bottom-right to zoom out / in / fit.
 *  `fitKey` changes (new chart, new layout) → place the content again: centred when it fits; otherwise start of the growth
 *  axis (`grow`) at the edge and the root centred on the other axis. `focus` = data-node key to bring to the centre. */
export default function Viewport({ children, fitKey, grow, focus }: { children: ReactNode; fitKey: string; grow: 'x' | 'y'; focus?: string | null }) {
  const box = useRef<HTMLDivElement>(null)
  const content = useRef<HTMLDivElement>(null)
  const drag = useRef<{ sx: number; sy: number; x: number; y: number; moved: boolean } | null>(null)
  const [v, setV] = useState<View>({ x: 0, y: 0, z: 1 })
  const pin = useRef<{ key: string; x: number; y: number } | null>(null)   // node the user just pressed: stays put when the tree grows or shrinks

  const fit = useCallback((auto: boolean) => {
    const b = box.current, c = content.current
    if (!b || !c) return
    const W = c.offsetWidth, H = c.offsetHeight, bw = b.clientWidth, bh = b.clientHeight
    const full = Math.min(1, (bw - 32) / W, (bh - 32) / H)
    const z = clamp(auto ? Math.max(full, AUTO_MIN) : full)
    const root = c.querySelector<HTMLElement>('[data-node]')
    const cr = c.getBoundingClientRect(), s = cr.width / W || 1
    const rr = root?.getBoundingClientRect()
    const rx = rr ? (rr.left - cr.left + rr.width / 2) / s : W / 2, ry = rr ? (rr.top - cr.top + rr.height / 2) / s : H / 2
    const place = (size: number, room: number, rootC: number, main: boolean) =>
      size * z <= room - 32 ? (room - size * z) / 2 : main ? 16 : room / 2 - rootC * z
    setV({ z, x: place(W, bw, rx, grow === 'x'), y: place(H, bh, ry, grow === 'y') })
  }, [grow])

  useLayoutEffect(() => { pin.current = null; fit(true) }, [fit, fitKey])

  useEffect(() => {
    const c = content.current
    if (!c) return
    const ro = new ResizeObserver(() => {
      const p = pin.current
      pin.current = null
      const el = p ? c.querySelector<HTMLElement>(`[data-node="${CSS.escape(p.key)}"]`) : null
      if (!p || !el) return
      const r = el.getBoundingClientRect()
      if (r.left !== p.x || r.top !== p.y) setV((o) => ({ ...o, x: o.x + p.x - r.left, y: o.y + p.y - r.top }))
    })
    ro.observe(c)
    return () => ro.disconnect()
  }, [])

  useEffect(() => {
    const b = box.current, c = content.current
    const el = focus ? c?.querySelector<HTMLElement>(`[data-node="${CSS.escape(focus)}"]`) : null
    if (!b || !c || !el) return
    const r = el.getBoundingClientRect(), cr = c.getBoundingClientRect()
    const s = cr.width / c.offsetWidth || 1                                   // scale currently on screen
    const ux = (r.left - cr.left + r.width / 2) / s, uy = (r.top - cr.top + r.height / 2) / s   // centre, unscaled
    setV((o) => {
      const z = Math.max(o.z, 0.8)
      return { z, x: b.clientWidth / 2 - ux * z, y: b.clientHeight / 2 - uy * z }
    })
  }, [focus, fitKey])

  const zoom = (f: number) => setV((o) => {
    const b = box.current
    const z = clamp(o.z * f)
    if (!b) return { ...o, z }
    const cx = b.clientWidth / 2, cy = b.clientHeight / 2
    return { z, x: cx - ((cx - o.x) * z) / o.z, y: cy - ((cy - o.y) * z) / o.z }
  })

  return (
    <div ref={box} className="relative h-[calc(100vh-22rem)] min-h-[24rem] overflow-hidden rounded-xl border bg-card bg-[radial-gradient(var(--border)_1px,transparent_1px)] bg-size-[16px_16px] shadow-xs cursor-grab active:cursor-grabbing select-none"
      onPointerDownCapture={(e) => {
        const el = (e.target as HTMLElement).closest<HTMLElement>('[data-node]')
        const r = el?.getBoundingClientRect()
        pin.current = el && r ? { key: el.dataset.node ?? '', x: r.left, y: r.top } : null
      }}
      onPointerDown={(e) => { drag.current = { sx: e.clientX, sy: e.clientY, x: v.x, y: v.y, moved: false } }}
      onPointerMove={(e) => {
        const d = drag.current
        if (!d) return
        const dx = e.clientX - d.sx, dy = e.clientY - d.sy
        if (!d.moved && Math.abs(dx) + Math.abs(dy) < 5) return
        d.moved = true
        setV((o) => ({ ...o, x: d.x + dx, y: d.y + dy }))
      }}
      onPointerUp={() => { setTimeout(() => { drag.current = null }, 0) }}
      onPointerLeave={() => { drag.current = null }}
      onClickCapture={(e) => { if (drag.current?.moved) { e.stopPropagation(); e.preventDefault() } }}>
      <div ref={content} className="absolute left-0 top-0 origin-top-left w-max" style={{ transform: `translate(${v.x}px, ${v.y}px) scale(${v.z})` }}>
        {children}
      </div>
      <div className="absolute bottom-3 right-3 flex items-center gap-1 rounded-lg border bg-card px-2 py-1 shadow-sm" onPointerDown={(e) => e.stopPropagation()}>
        <span className="px-1 text-xs text-muted-foreground">Zoom {Math.round(v.z * 100)}%</span>
        <Button variant="ghost" size="icon" className="size-8" aria-label="Thu nhỏ" onClick={() => zoom(1 / STEP)}><ZoomOut className="size-4" /></Button>
        <Button variant="ghost" size="icon" className="size-8" aria-label="Phóng to" onClick={() => zoom(STEP)}><ZoomIn className="size-4" /></Button>
        <Button variant="ghost" size="icon" className="size-8" aria-label="Vừa khung" onClick={() => fit(false)}><Maximize2 className="size-4" /></Button>
      </div>
    </div>
  )
}
