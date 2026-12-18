"""HTTP server: serves the frontend files and the JSON API under /api/."""
import json
import sys
import threading
import traceback
import webbrowser
from http import cookies
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

from . import auth, config, db
from . import routes  # noqa: F401  (registers every API route)
from .router import ApiError, FileResponse, Request, resolve

CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".ico": "image/x-icon",
    ".woff2": "font/woff2",
}

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "same-origin",
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' data: https: http:; style-src 'self' 'unsafe-inline'; "
        "script-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
    ),
}


class StoreHandler(BaseHTTPRequestHandler):
    server_version = "HMCollective/1.0"
    sys_version = ""

    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")

    def do_PUT(self):
        self._dispatch("PUT")

    def do_PATCH(self):
        self._dispatch("PATCH")

    def do_DELETE(self):
        self._dispatch("DELETE")

    # ---------- dispatch ----------

    def _dispatch(self, method: str) -> None:
        url = urlparse(self.path)
        if url.path.startswith("/api/"):
            self._handle_api(method, url)
        elif method == "GET":
            self._serve_static(url.path)
        else:
            self._send_json(405, {"error": "Method not allowed."})

    # ---------- API ----------

    def _handle_api(self, method, url) -> None:
        route, params = resolve(method, url.path)
        if route is None:
            found = params
            self._send_json(405 if found else 404, {"error": "Method not allowed." if found else "Not found."})
            return

        conn = db.connect()
        req = None
        download = None
        try:
            token = self._session_token()
            user = auth.user_for_token(conn, token)
            req = Request(method, url.path, parse_qs(url.query), self._read_json(), conn, user, token)
            if route.auth and not user:
                raise ApiError(401, "Please sign in to continue.")
            if route.auth == "admin" and not user["is_admin"]:
                raise ApiError(403, "You need an admin account to do that.")

            result = route.handler(req, **params)
            if isinstance(result, FileResponse):
                download, status, payload = result, 200, None
            else:
                status, payload = result if isinstance(result, tuple) else (200, result)
            conn.commit()
        except ApiError as err:
            conn.rollback()
            status, payload = err.status, {"error": err.message}
        except Exception:  # never leak internals to the browser
            conn.rollback()
            traceback.print_exc()
            status, payload = 500, {"error": "Something went wrong on our side. Please try again."}
        finally:
            conn.close()

        if download is not None:
            self._send_download(download)
            return

        extra = []
        if req is not None and status < 400:
            base = f"{config.SESSION_COOKIE}=%s; Path=/; HttpOnly; SameSite=Lax; Max-Age=%d"
            if req.set_session:
                extra.append(("Set-Cookie", base % (req.set_session, config.SESSION_DAYS * 86400)))
            elif req.clear_session:
                extra.append(("Set-Cookie", base % ("", 0)))
        self._send_json(status, payload, extra)

    def _session_token(self):
        header = self.headers.get("Cookie")
        if not header:
            return None
        jar = cookies.SimpleCookie()
        try:
            jar.load(header)
        except cookies.CookieError:
            return None
        morsel = jar.get(config.SESSION_COOKIE)
        return morsel.value if morsel else None

    def _read_json(self) -> dict:
        if self.command not in ("POST", "PUT", "PATCH"):
            return {}
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            raise ApiError(400, "Invalid Content-Length header.")
        if length > config.MAX_BODY_BYTES:
            raise ApiError(413, "Request body is too large.")
        if length <= 0:
            return {}
        if "application/json" not in (self.headers.get("Content-Type") or ""):
            raise ApiError(415, "Requests must be sent as JSON.")
        try:
            data = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeDecodeError):
            raise ApiError(400, "Request body is not valid JSON.")
        if not isinstance(data, dict):
            raise ApiError(400, "Request body must be a JSON object.")
        return data

    # ---------- static files ----------

    def _serve_static(self, path: str) -> None:
        root = config.FRONTEND_DIR.resolve()
        try:
            rel = unquote(path).lstrip("/")
            target = (root / rel).resolve() if rel else root / "index.html"
            if target.is_dir():
                target = target / "index.html"
            if not target.exists() and not target.suffix:
                target = target.with_suffix(".html")  # /shop -> shop.html
            ok = target.is_relative_to(root) and target.is_file()
        except (OSError, ValueError):
            ok = False
        if not ok:
            self._send_file(root / "404.html", 404)
            return
        self._send_file(target, 200)

    def _send_file(self, file_path, status: int) -> None:
        try:
            data = file_path.read_bytes()
        except OSError:
            self._send_json(404, {"error": "Not found."})
            return
        self.send_response(status)
        self.send_header("Content-Type", CONTENT_TYPES.get(file_path.suffix.lower(), "application/octet-stream"))
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self._security_headers()
        self.end_headers()
        self.wfile.write(data)

    # ---------- helpers ----------

    def _send_json(self, status: int, payload, extra_headers=()) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for name, value in extra_headers:
            self.send_header(name, value)
        self._security_headers()
        self.end_headers()
        self.wfile.write(body)

    def _send_download(self, file: FileResponse) -> None:
        # Bought files are personal: never cache them anywhere along the way.
        safe_name = "".join(c for c in file.filename if c.isalnum() or c in "-_.") or "download"
        self.send_response(200)
        self.send_header("Content-Type", file.content_type)
        self.send_header("Content-Length", str(len(file.data)))
        self.send_header("Content-Disposition", f'attachment; filename="{safe_name}"')
        self.send_header("Cache-Control", "private, no-store")
        self._security_headers()
        self.end_headers()
        self.wfile.write(file.data)

    def _security_headers(self) -> None:
        for name, value in SECURITY_HEADERS.items():
            self.send_header(name, value)

    def log_message(self, fmt, *args) -> None:
        sys.stderr.write(f"  {self.command or '-'} {self.path}  {args[1] if len(args) > 1 else ''}\n")


def main(open_browser: bool = False) -> None:
    print(f"\nStarting {config.STORE_NAME}...")
    db.init_db()
    try:
        server = ThreadingHTTPServer((config.HOST, config.PORT), StoreHandler)
    except OSError:
        sys.exit(
            f"\n  Port {config.PORT} is already in use. Stop the other server, or run with another port:\n"
            f"    PowerShell:  $env:PORT=8001; python server.py\n"
        )

    host = "localhost" if config.HOST in ("127.0.0.1", "0.0.0.0") else config.HOST
    url = f"http://{host}:{config.PORT}"
    print(f"\n  {config.STORE_NAME} is running at {url}")
    print("  Press Ctrl+C to stop.\n")
    if open_browser:
        threading.Timer(0.6, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down. Bye!")
    finally:
        server.server_close()
