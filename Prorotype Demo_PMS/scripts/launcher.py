"""Double-click launcher of the demo ("Chạy Demo PMS.bat"): start DB, backend, frontend, open the default browser,
and shut everything down when the last localhost tab is closed (or when this window is closed).
Set PMS_LAUNCHER_NO_BROWSER=1 to start without opening a browser (used to test the launcher)."""
import ctypes
import os
import sys
import time
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from launch import processes as P  # noqa: E402
from launch.presence import PORT, Tabs, serve  # noqa: E402

URL = f'http://localhost:{P.FRONTEND_PORT}/'
GRACE = 10              # s with no open tab before shutting down (a page reload closes and reopens a tab)
NO_TAB_LIMIT = 600      # s: nobody ever opened the app -> stop


def say(msg: str) -> None:
    print(time.strftime('%H:%M:%S'), msg, flush=True)


class Demo:
    def __init__(self):
        self.backend = self.frontend = None
        self.started_db = False
        self.stopped = False

    def start(self) -> None:
        busy = [p for p in (P.BACKEND_PORT, P.FRONTEND_PORT, PORT) if P.port_in_use(p)]
        if busy:
            say(f'Cổng {busy} đang bận: có thể app đã chạy ở cửa sổ khác. Mở trình duyệt và thoát.')
            webbrowser.open(URL)
            sys.exit(0)
        say('Bật PostgreSQL…')
        try:
            self.started_db = P.start_db()
            say('Cập nhật cấu trúc DB demo theo code mới (chỉ thêm, giữ dữ liệu)…')
            P.migrate_db()
        except RuntimeError as e:
            say(str(e))
            self.stop()
            sys.exit(1)
        say('Bật backend (:8000) và frontend (:5173)…')
        self.backend, self.frontend = P.start_backend(), P.start_frontend()
        if not (P.wait_http(f'http://127.0.0.1:{P.BACKEND_PORT}/api/health', 90) and P.wait_http(URL, 90)):
            say(f'Không bật được app. Xem log ở {P.RUN_LOGS}.')
            self.stop()
            sys.exit(1)

    def stop(self) -> None:
        if self.stopped:
            return
        self.stopped = True
        say('Tắt frontend, backend…')
        P.kill_tree(self.frontend)
        P.kill_tree(self.backend)
        if self.started_db:
            say('Tắt PostgreSQL…')
            P.stop_db()
        say('Đã tắt hết.')


def main() -> None:
    demo = Demo()
    handler = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_uint)(lambda _event: (demo.stop(), True)[1])
    ctypes.windll.kernel32.SetConsoleCtrlHandler(handler, True)      # closing this window also shuts down
    demo.start()
    tabs = Tabs()
    serve(tabs)
    say(f'App chạy ở {URL}. Đóng mọi tab localhost thì app tự tắt (hoặc đóng cửa sổ này).')
    say(f'Cửa sổ này hiện log của backend [BE] và frontend [FE]; bản đầy đủ ở {P.RUN_LOGS}.')
    if os.environ.get('PMS_LAUNCHER_NO_BROWSER') != '1':
        webbrowser.open(URL)
    started, empty_since = time.time(), None
    try:
        while True:
            time.sleep(1)
            if demo.backend.poll() is not None or demo.frontend.poll() is not None:
                say(f'Backend hoặc frontend đã dừng bất thường. Xem log ở {P.RUN_LOGS}.')
                break
            if not tabs.ever_seen:
                if time.time() - started > NO_TAB_LIMIT:
                    say('Không có tab nào mở app sau 10 phút.')
                    break
                continue
            if tabs.open_count():
                empty_since = None
            elif empty_since is None:
                empty_since = time.time()
            elif time.time() - empty_since >= GRACE:
                say('Đã đóng mọi tab localhost.')
                break
    except KeyboardInterrupt:
        pass
    demo.stop()
    time.sleep(2)


if __name__ == '__main__':
    main()
