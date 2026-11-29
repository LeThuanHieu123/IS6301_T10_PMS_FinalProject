# feedback-close-servers

> Open localhost dev servers (ports) only to check/review/test; stop them right after; user starts the demo with the shortcut

Only start PMS dev servers (vite 5173/5174, uvicorn 8000/8001) when I need to check, review or test. Stop them as soon as that check is done (preview_stop; Stop-Process for ones another session left behind), or tell the user to close them. Keep Postgres 5432 running: it is the database, not app code. The user runs the demo with `Chạy Demo PMS.bat` (scripts/launcher.py).

**Why:** on 18/11/2026 the user found stale servers from another session (5173/8000) still running old code, using RAM, and making it look as if INC-2 changes had not landed. The user wants the demo to start clean and fast from the shortcut.

**How to apply:** after any UI check, reset the demo DB if I changed it, stop every server I started, then check with Get-NetTCPConnection that only 5432 is still listening. Say in the reply which servers I stopped. Related: [feedback-ui-verification](feedback-ui-verification.md).
