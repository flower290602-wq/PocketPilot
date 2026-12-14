"""PocketPilot: explicit-consent, local-network desktop control."""
import argparse
import hmac
import io
import ipaddress
import json
import secrets
import ssl
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KEYS = {"enter", "backspace", "tab", "esc", "space", "up", "down", "left", "right", "delete", "home", "end", "pageup", "pagedown"}


def validate_action(data):
    if not isinstance(data, dict):
        raise ValueError("Expected an object")
    kind = data.get("kind")
    if not isinstance(kind, str):
        raise ValueError("Invalid action kind")
    if kind in {"tap", "double", "right"}:
        x, y = data.get("x"), data.get("y")
        if any(type(v) not in (int, float) or not 0 <= v <= 1 for v in (x, y)):
            raise ValueError("Coordinates must be normalized")
        return kind, x, y
    if kind == "scroll":
        n = data.get("amount")
        if type(n) is not int or not -8 <= n <= 8 or n == 0:
            raise ValueError("Invalid scroll amount")
        return kind, n
    if kind == "text":
        value = data.get("text")
        if not isinstance(value, str) or not 1 <= len(value) <= 200 or any(not 32 <= ord(c) <= 126 for c in value):
            raise ValueError("Use 1-200 printable ASCII characters")
        return kind, value
    if kind == "key" and isinstance(data.get("key"), str) and data["key"] in KEYS:
        return kind, data["key"]
    raise ValueError("Unsupported action")


class Session:
    def __init__(self, pin=None, clock=time.monotonic):
        self.pin = pin or f"{secrets.randbelow(100000000):08d}"
        self.clock = clock
        self.token = None
        self.expires = 0
        self.failures = 0
        self.lock = threading.Lock()

    def pair(self, pin):
        with self.lock:
            if self.token or self.failures >= 5:
                return None
            if not isinstance(pin, str) or not hmac.compare_digest(pin.encode(), self.pin.encode()):
                self.failures += 1
                return None
            self.token = secrets.token_urlsafe(32)
            self.expires = self.clock() + 15 * 60
            return self.token

    def allowed(self, token):
        with self.lock:
            return bool(self.token and isinstance(token, str) and self.clock() < self.expires and hmac.compare_digest(token.encode(), self.token.encode()))

    def revoke(self):
        with self.lock:
            self.expires = 0


class Desktop:
    def __init__(self):
        import pyautogui
        self.gui = pyautogui
        self.gui.FAILSAFE = True
        self.lock = threading.Lock()

    def frame(self):
        with self.lock:
            image = self.gui.screenshot().convert("RGB")
            image.thumbnail((1280, 1280))
            out = io.BytesIO()
            image.save(out, format="JPEG", quality=65)
            return out.getvalue()

    def act(self, action):
        with self.lock:
            kind, *args = action
            if kind in {"tap", "double", "right"}:
                w, h = self.gui.size()
                x = round(args[0] * (w - 1)); y = round(args[1] * (h - 1))
                if kind == "double": self.gui.doubleClick(x, y, interval=0.12)
                else: self.gui.click(x, y, button="right" if kind == "right" else "left")
            elif kind == "scroll": self.gui.scroll(args[0])
            elif kind == "text": self.gui.write(args[0], interval=0.01)
            elif kind == "key": self.gui.press(args[0])


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, fmt, *args):
        # No request body, token, screen content or typed text in logs.
        pass

    def reply(self, status, body=b"", mime="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' blob:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)

    def json_reply(self, code, data):
        self.reply(code, json.dumps(data).encode())

    def valid_host(self):
        return self.headers.get("Host") == self.server.host_header

    def authorized(self):
        header = self.headers.get("Authorization", "")
        return header.startswith("Bearer ") and self.server.session.allowed(header[7:])

    def do_GET(self):
        if not self.valid_host(): return self.json_reply(403, {"error": "Host not allowed"})
        paths = {"/": ("index.html", "text/html; charset=utf-8"), "/app.js": ("app.js", "application/javascript"), "/style.css": ("style.css", "text/css")}
        if self.path in paths:
            name, mime = paths[self.path]
            return self.reply(200, (ROOT / "web" / name).read_bytes(), mime)
        if self.path == "/api/frame":
            if not self.authorized(): return self.json_reply(401, {"error": "Pair first"})
            try: return self.reply(200, self.server.desktop.frame(), "image/jpeg")
            except Exception: return self.json_reply(503, {"error": "Screen unavailable"})
        return self.json_reply(404, {"error": "Not found"})

    def do_POST(self):
        if not self.valid_host() or self.headers.get("Origin") != self.server.origin:
            return self.json_reply(403, {"error": "Origin not allowed"})
        if self.headers.get("Content-Type") != "application/json":
            return self.json_reply(415, {"error": "JSON required"})
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 2048: raise ValueError()
            data = json.loads(self.rfile.read(n))
            if not isinstance(data, dict): raise ValueError()
        except (ValueError, UnicodeError):
            return self.json_reply(400, {"error": "Invalid request"})
        if self.path == "/api/pair":
            token = self.server.session.pair(data.get("pin"))
            return self.json_reply(200, {"token": token}) if token else self.json_reply(403, {"error": "Pairing denied; restart host if locked"})
        if not self.authorized(): return self.json_reply(401, {"error": "Session expired"})
        if self.path == "/api/disconnect":
            self.server.session.revoke()
            return self.json_reply(200, {"ok": True})
        if self.path != "/api/action": return self.json_reply(404, {"error": "Not found"})
        try:
            action = validate_action(data)
            self.server.desktop.act(action)
        except ValueError as exc: return self.json_reply(400, {"error": str(exc)})
        except Exception:
            self.server.session.revoke()
            return self.json_reply(503, {"error": "Control stopped on host; restart to reconnect"})
        return self.json_reply(200, {"ok": True})


class Server(ThreadingHTTPServer):
    daemon_threads = True
    def get_request(self):
        sock, addr = super().get_request()
        sock.settimeout(5)
        return sock, addr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", required=True, help="Your specific private IPv4 Wi-Fi address")
    parser.add_argument("--port", type=int, default=8443)
    parser.add_argument("--cert", default="tls/cert.pem")
    parser.add_argument("--key", default="tls/key.pem")
    args = parser.parse_args()
    ip = ipaddress.ip_address(args.host)
    private = any(ip in ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")) if ip.version == 4 else False
    if not private: parser.error("Choose a private IPv4 LAN interface; no public or wildcard binding")
    if not 1024 <= args.port <= 65535: parser.error("Port must be 1024-65535")
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(args.cert, args.key)
    print("Only use on a trusted private network. The connected device can see and control your primary screen.")
    if input("Type ALLOW to start a visible 15-minute control session: ").strip() != "ALLOW": return
    with Server((args.host, args.port), Handler) as server:
        server.host_header = f"{args.host}:{args.port}"
        server.origin = "https://" + server.host_header
        server.session = Session()
        server.desktop = Desktop()
        server.socket = ctx.wrap_socket(server.socket, server_side=True)
        print(f"PocketPilot is ON: {server.origin}\nOne-time pairing PIN: {server.session.pin}\nPress Ctrl+C to stop immediately. Do not share PIN.")
        try: server.serve_forever(poll_interval=0.2)
        except KeyboardInterrupt: pass
        finally: server.session.revoke(); print("PocketPilot stopped.")


if __name__ == "__main__": main()
