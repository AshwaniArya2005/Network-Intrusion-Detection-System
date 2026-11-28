"""A tiny local HTTP server with Range support and fault injection, for testing src/data_streaming.py without the network."""
from __future__ import annotations

import io
import re
import threading
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def make_zip(entries: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in entries.items():
            z.writestr(name, data)
    return buf.getvalue()


class RangeServer:
    """Serves `payload` at /file.zip. `fail_first`: number of range requests that fail with HTTP 503 before succeeding (per server); `ranges=False`: no Accept-Ranges;
    `truncate_first`: the first N range responses are cut short (a dropped connection)."""

    def __init__(self, payload: bytes, fail_first: int = 0, ranges: bool = True, truncate_first: int = 0):
        outer = self
        self.payload, self.requests, self.fail_first, self.truncate_first = payload, [], fail_first, truncate_first

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _headers(self, status: int, length: int, extra: dict | None = None):
                self.send_response(status)
                self.send_header("Content-Length", str(length))
                self.send_header("ETag", '"test-etag"')
                self.send_header("Last-Modified", "Mon, 03 Apr 2023 14:53:27 GMT")
                if ranges:
                    self.send_header("Accept-Ranges", "bytes")
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()

            def do_HEAD(self):
                self._headers(200, len(outer.payload))

            def do_GET(self):
                m = re.match(r"bytes=(\d+)-(\d+)", self.headers.get("Range", ""))
                if not m:
                    self._headers(200, len(outer.payload))
                    self.wfile.write(outer.payload)
                    return
                a, b = int(m.group(1)), min(int(m.group(2)), len(outer.payload) - 1)
                outer.requests.append((a, b))
                if outer.fail_first > 0:
                    outer.fail_first -= 1
                    self._headers(503, 0)
                    return
                body = outer.payload[a:b + 1]
                self._headers(206, len(body), {"Content-Range": f"bytes {a}-{b}/{len(outer.payload)}"})
                if outer.truncate_first > 0:
                    outer.truncate_first -= 1
                    self.wfile.write(body[: len(body) // 2])                    # fewer bytes than announced, then the connection closes
                    self.close_connection = True
                    return
                self.wfile.write(body)

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}/file.zip"
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.httpd.shutdown()
        self.httpd.server_close()
