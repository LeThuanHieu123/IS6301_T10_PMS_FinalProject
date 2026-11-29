// Tells the double-click launcher (scripts/launcher.py) that this tab is open, so it can shut the demo down
// when the last localhost tab is closed. Only active when the app runs in Vite mode "launcher"; does nothing otherwise.
const PING_EVERY_MS = 15_000

export function startPresence(): void {
  if (import.meta.env.MODE !== 'launcher') return
  const tab = crypto.randomUUID()
  const ping = () => {
    fetch(`/launcher/ping?tab=${tab}`, { method: 'POST', keepalive: true }).catch(() => {})
  }
  ping()
  window.setInterval(ping, PING_EVERY_MS)
  window.addEventListener('pagehide', () => {
    navigator.sendBeacon(`/launcher/close?tab=${tab}`)
  })
}
