"""Short-lived loopback link for one fixed viewer invocation."""

import json
import os
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LIFETIME = 8 * 60 * 60

# GETs (including link preview requests) never launch a process. A visible
# browser tab sends a same-origin request with no file or command parameters.
_PAGE = b"""<!doctype html>
<html lang="en"><meta charset="utf-8"><title>GridForge</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
body {background:#0f141c;color:#dce9f3;font:16px system-ui;margin:0;
      display:grid;place-items:center;min-height:100vh}
main {max-width:28rem;padding:2rem}
h1 {color:#70efce;font-size:1.15rem}
p {line-height:1.6}
button {background:#70efce;color:#092529;padding:.65rem 1rem;
        border:none;border-radius:6px;cursor:pointer;font:inherit}
</style>
<main><h1>GridForge</h1><p role="status">Opening the 3D viewer...</p>
<button hidden>Open again</button></main>
<script>
const statusText = document.querySelector("p"), button = document.querySelector("button");
async function launch() {
  button.hidden = true;
  statusText.textContent = "Opening the 3D viewer...";
  try {
    const response = await fetch(location.pathname, {
      method: "POST", headers: {"X-GridForge": "view"}, credentials: "omit"
    });
    const data = await response.json();
    statusText.textContent = response.ok
      ? "Viewer opened in a separate window. You can close this tab."
      : data.error;
  } catch {
    statusText.textContent = "This local link is unavailable. Ask for a new GridForge link.";
  }
  button.hidden = false;
}
button.onclick = launch;
function visible() {
  if (document.visibilityState !== "visible") return;
  document.removeEventListener("visibilitychange", visible);
  launch();
}
document.addEventListener("visibilitychange", visible);
visible();
</script></html>"""


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        # The request path is a private capability.
        pass

    def _valid(self):
        return (
            self.path == self.server.route
            and self.headers.get("Host") == self.server.authority
            and time.monotonic() < self.server.deadline
        )

    def _send(self, code, body, mime="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
            "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._valid():
            return self._send(404, b"{}")
        self._send(200, _PAGE, "text/html; charset=utf-8")

    def do_POST(self):
        if (
            not self._valid()
            or self.headers.get("Origin") != self.server.origin
            or self.headers.get("X-GridForge") != "view"
            or self.headers.get("Content-Length", "0") != "0"
            or "Transfer-Encoding" in self.headers
        ):
            return self._send(403, b"{}")
        if not self.server.busy.acquire(blocking=False):
            return self._send(409, b'{"error":"GridForge is already opening."}')
        try:
            self.server.launch()
        except (OSError, ValueError) as error:
            self._send(500, json.dumps({"error": str(error)}).encode())
        else:
            self._send(200, b'{"opened":true}')
        finally:
            self.server.busy.release()


class Launcher(ThreadingHTTPServer):
    def __init__(self, launch):
        super().__init__(("127.0.0.1", 0), _Handler)
        self.authority = f"127.0.0.1:{self.server_port}"
        self.origin = "http://" + self.authority
        self.route = "/view/" + secrets.token_urlsafe(24)
        self.deadline = time.monotonic() + LIFETIME
        self.launch = launch
        self.busy = threading.Lock()

    def get_request(self):
        conn, address = super().get_request()
        conn.settimeout(5)
        return conn, address


def serve(launch, ready):
    with Launcher(launch) as server:
        ready(
            {
                "url": server.origin + server.route,
                "expires_in": LIFETIME,
                "pid": os.getpid(),
            }
        )
        while (remaining := server.deadline - time.monotonic()) > 0:
            server.timeout = remaining
            server.handle_request()
