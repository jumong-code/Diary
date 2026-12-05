"""Private Diary: a password-protected diary that runs only on your own computer.

Run this file (or double-click "My Diary.vbs" on Windows). It starts a small local
server and opens the diary in its own window. Entries are saved in diary.json next
to this file. Nothing is ever sent over the internet.
"""
import hashlib
import hmac
import html
import json
import os
import secrets
import shutil
import socket
import subprocess
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8765
HOST = "127.0.0.1"  # local only: nobody else on the network can reach the diary
HERE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(HERE, "static")
DATA = os.path.join(HERE, "diary.json")  # your entries
LOCK = os.path.join(HERE, "lock.json")  # your salted password hash (created on first run)
ITERS = 200_000
MIN_PASSWORD = 4
SESSIONS = set()  # logins that are valid right now; cleared whenever the diary stops


# ---------------------------------------------------------------- entries ---
def migrate(d):
    """Convert the very first file format (days + dump) into the entries list."""
    if isinstance(d.get("entries"), list):
        return d
    entries, n = [], int(time.time() * 1000)

    def make(date, text):
        nonlocal n
        n += 1
        body = html.escape(text).replace("\n", "<br>")
        return {"id": n, "date": date, "mood": "", "tags": "", "title": "", "html": body}

    for k, v in (d.get("days") or {}).items():
        entries.append(make(k, v))
    for item in d.get("dump") or []:
        entries.append(make("", item.get("text", "")))
    return {"entries": entries}


def load():
    try:
        with open(DATA, encoding="utf-8") as f:
            return migrate(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        return {"entries": []}


def write_atomic(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)  # atomic, so a crash can never leave a half-written file


# --------------------------------------------------------------- password ---
def hash_pw(pw, salt_hex, iters):
    return hashlib.pbkdf2_hmac("sha256", pw.encode("utf-8"), bytes.fromhex(salt_hex), iters).hex()


def has_password():
    return os.path.exists(LOCK)


def set_pw(pw):
    salt = secrets.token_hex(16)
    write_atomic(LOCK, {"salt": salt, "iters": ITERS, "hash": hash_pw(pw, salt, ITERS)})


def check_pw(pw):
    try:
        with open(LOCK, encoding="utf-8") as f:
            d = json.load(f)
        return hmac.compare_digest(hash_pw(pw, d["salt"], d["iters"]), d["hash"])
    except (FileNotFoundError, json.JSONDecodeError, KeyError, ValueError):
        return False


# ----------------------------------------------------------------- server ---
class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype, headers=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code, obj=None, headers=None):
        self._send(code, json.dumps(obj or {}).encode("utf-8"), "application/json", headers)

    def _file(self, name, ctype):
        try:
            with open(os.path.join(STATIC, name), "rb") as f:
                self._send(200, f.read(), ctype)
        except FileNotFoundError:
            self._send(404, b"Not found", "text/plain")

    def _token(self):
        for part in self.headers.get("Cookie", "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == "diary_session":
                return v
        return ""

    def _authed(self):
        return self._token() in SESSIONS

    def _body(self):
        n = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(n).decode("utf-8"))

    def _start_session(self):
        token = secrets.token_urlsafe(32)
        SESSIONS.add(token)
        cookie = f"diary_session={token}; Path=/; HttpOnly; SameSite=Strict"
        self._json(200, headers={"Set-Cookie": cookie})

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._file("index.html", "text/html; charset=utf-8")
        elif self.path == "/icon.png":
            self._file("icon.png", "image/png")
        elif self.path == "/api/status":
            self._json(200, {"setup": not has_password()})
        elif self.path == "/api/data":
            if not self._authed():
                return self._json(401)
            self._json(200, load())
        else:
            self._send(404, b"Not found", "text/plain")

    def do_POST(self):
        try:
            if self.path == "/api/setup":  # first run only: choose a password
                pw = str(self._body().get("password", ""))
                if has_password() or len(pw) < MIN_PASSWORD:
                    return self._json(400)
                set_pw(pw)
                return self._start_session()
            if self.path == "/api/login":
                if check_pw(str(self._body().get("password", ""))):
                    return self._start_session()
                time.sleep(1)  # slows down password guessing
                return self._json(401)
            if self.path == "/api/logout":
                SESSIONS.discard(self._token())
                return self._json(200, headers={"Set-Cookie": "diary_session=; Path=/; Max-Age=0"})
            if not self._authed():
                return self._json(401)
            if self.path == "/api/data":
                d = self._body()
                if not isinstance(d.get("entries"), list):
                    raise ValueError
                write_atomic(DATA, d)
                return self._json(200)
            if self.path == "/api/password":
                b = self._body()
                if not check_pw(str(b.get("old", ""))):
                    time.sleep(1)
                    return self._json(403)
                new = str(b.get("new", ""))
                if len(new) < MIN_PASSWORD:
                    raise ValueError
                set_pw(new)
                return self._json(200)
            self._send(404, b"Not found", "text/plain")
        except (ValueError, json.JSONDecodeError):
            self._json(400)

    def log_message(self, *args):
        pass  # keep the console quiet


# ----------------------------------------------------------------- window ---
def already_running():
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex((HOST, PORT)) == 0


def find_browser():
    """Edge or Chrome can show the diary as its own window, with no tabs or address bar."""
    paths = []
    for env in ("PROGRAMFILES(X86)", "PROGRAMFILES", "LOCALAPPDATA"):
        base = os.environ.get(env)
        if base:
            paths += [os.path.join(base, r"Microsoft\Edge\Application\msedge.exe"),
                      os.path.join(base, r"Google\Chrome\Application\chrome.exe")]
    paths.append("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    for name in ("msedge", "google-chrome", "chromium", "chrome"):
        found = shutil.which(name)
        if found:
            paths.append(found)
    return next((p for p in paths if os.path.exists(p)), None)


def open_window(url, browser):
    """Open the diary as an app window. Returns the process, so we know when it is closed."""
    profile = os.path.join(HERE, ".window-profile")  # own profile: closing the window ends the process
    return subprocess.Popen([browser, f"--app={url}", f"--user-data-dir={profile}",
                             "--window-size=1200,820", "--no-first-run", "--no-default-browser-check"])


def main():
    url = f"http://{HOST}:{PORT}/"
    browser = find_browser()
    if already_running():  # the diary is already running: just bring up a window
        if browser:
            open_window(url, browser)
        else:
            webbrowser.open(url)
        return
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    if browser:
        open_window(url, browser).wait()  # waits here until you close the diary window
        server.shutdown()                 # then the diary stops by itself
    else:
        webbrowser.open(url)              # no Edge or Chrome found: use a normal browser tab
        print(f"Diary running at {url}\nPress Ctrl+C or close this window to stop it.")
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
