// Web copy: first module of the bundle (vite.web.config.ts puts it before everything in src/main.tsx), so the
// recorded API is in place before src/data/api.ts creates its client, then a small notice says what this copy is.
import { install } from './mock'

install()

function notice() {
  const el = document.createElement('div')
  el.textContent = 'Bản xem web · dữ liệu demo ghi sẵn (ngày hệ thống ở đầu trang) · chỉ xem, không lưu · mật khẩu gõ gì cũng được'
  el.setAttribute('role', 'note')
  el.style.cssText = 'position:fixed;left:50%;bottom:8px;transform:translateX(-50%);z-index:60;pointer-events:none;'
    + 'max-width:calc(100% - 32px);padding:4px 12px;border-radius:999px;font:12px/1.5 system-ui,sans-serif;'
    + 'background:rgba(15,23,42,.82);color:#fff;text-align:center'
  document.body.appendChild(el)
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', notice)
else notice()
