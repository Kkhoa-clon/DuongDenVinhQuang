"""Chạy trang Đường Đến Vinh Quang trên URL local dễ nhớ."""
from __future__ import annotations

import ctypes
import http.server
import os
import socket
import socketserver
import subprocess
import sys
import threading
import webbrowser
from urllib.parse import urlparse

PORT = 1111
BIND = "127.0.0.1"
FRIENDLY_HOST = "11a1"
HOSTS_PATH = r"C:\Windows\System32\drivers\etc\hosts"
HOSTS_LINE = "127.0.0.1  11a1  # Duong Den Vinh Quang 11A1"
APP_PAGES = {
    "/",
    "/khan-gia",
    "/admin",
    "/dieu-khien",
    "/thisinh-1",
    "/thisinh-2",
    "/thisinh-3",
    "/thisinh-4",
    "/player-1",
    "/player-2",
    "/player-3",
    "/player-4",
}
os.chdir(os.path.dirname(os.path.abspath(__file__)))


def hosts_ready() -> bool:
    try:
        return socket.getaddrinfo(FRIENDLY_HOST, PORT, socket.AF_INET)[0][4][0] == "127.0.0.1"
    except OSError:
        return False


def hosts_has_entry() -> bool:
    try:
        text = open(HOSTS_PATH, encoding="utf-8", errors="ignore").read()
    except OSError:
        return False
    return any(
        not line.lstrip().startswith("#") and FRIENDLY_HOST in line.split()
        for line in text.splitlines()
    )


def write_hosts_entry() -> bool:
    if hosts_has_entry():
        return True
    try:
        with open(HOSTS_PATH, "a", encoding="utf-8") as handle:
            handle.write("\n" + HOSTS_LINE + "\n")
        subprocess.run(["ipconfig", "/flushdns"], capture_output=True, check=False)
        return True
    except OSError:
        return False


def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def ensure_friendly_host() -> None:
    if hosts_ready() or write_hosts_entry():
        return
    if os.name != "nt" or is_admin() or not sys.stdin.isatty():
        return
    print("  Can quyen Administrator mot lan de dat URL: http://11a1:1111/")
    print("  Xac nhan hop thoai UAC neu Windows hoi...")
    sys.stdout.flush()
    script = os.path.abspath(__file__).replace("'", "''")
    subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            (
                "Start-Process -FilePath py -ArgumentList @('-3','-u',"
                f"'{script}','--setup-hosts') -Verb RunAs -Wait"
            ),
        ],
        check=False,
    )


def page_url() -> str:
    if hosts_ready():
        return f"http://{FRIENDLY_HOST}:{PORT}/"
    return f"http://localhost:{PORT}/"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        route = (parsed.path.rstrip("/") or "/").lower()
        if route in APP_PAGES:
            self.path = "/index.html"
        return super().do_GET()

    def log_message(self, format: str, *args: object) -> None:
        sys.stdout.write("  " + (format % args) + "\n")
        sys.stdout.flush()


class ReuseTCPServer(socketserver.TCPServer):
    allow_reuse_address = True


def main() -> None:
    if "--setup-hosts" in sys.argv:
        sys.exit(0 if write_hosts_entry() else 1)

    ensure_friendly_host()

    try:
        httpd = ReuseTCPServer((BIND, PORT), QuietHandler)
    except OSError as exc:
        print(f"Khong mo duoc cong {PORT}: {exc}")
        print("Dong tien trinh dang dung cong nay roi chay lai.")
        sys.exit(1)

    url = page_url().rstrip("/")
    print()
    print("  Duong Den Vinh Quang | 11A1")
    print(f"  Khan gia : {url}/")
    print(f"  Admin    : {url}/admin")
    print(f"  Thi sinh : {url}/thisinh-1  ...  /thisinh-4")
    print("  Nhan Ctrl+C de dung.")
    print()
    sys.stdout.flush()

    worker = threading.Thread(target=httpd.serve_forever, daemon=True)
    worker.start()
    webbrowser.open(url + "/")
    try:
        worker.join()
    except KeyboardInterrupt:
        print("\n  Da dung server.")
    finally:
        httpd.shutdown()
        httpd.server_close()


if __name__ == "__main__":
    main()
