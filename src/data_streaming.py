"""Read a remote ZIP archive WITHOUT storing it: HTTP range requests behind a file object that Python's own `zipfile` can use.

    url = "https://.../CSECICIDS2018_improved.zip"
    with RangeFile(url) as f, zipfile.ZipFile(f) as zf:
        for info in zf.infolist(): ...                      # only the central directory (a few KB) is fetched
        with zf.open("Wednesday-14-02-2018.csv") as csv:    # entries are fetched and inflated sequentially, in blocks
            for chunk in pd.read_csv(csv, chunksize=100_000): ...

What this gives and what it does not:
- Nothing is written to disk by this module. Memory is a few blocks (default 4 MB each) plus whatever the caller holds.
- `zipfile` verifies the CRC-32 of an entry when the entry has been read to its end (`BadZipFile` on a mismatch): a complete pass over an entry is a checked pass. A partial read cannot be checked.
- A dropped connection inside a block is retried (with a growing pause) and resumes at the SAME byte offset: the inflating state lives in the caller's `ZipExtFile`, so nothing is re-read.
- A process crash cannot resume in the middle of a deflate stream (the decompressor state cannot be saved): `stream_entry_parts` in scripts/stream_cic2018.py therefore works per entry, writes
  complete output parts, records them in a manifest and, after a restart, re-reads the entry from its start while verifying that the already written parts are identical.
"""
from __future__ import annotations

import http.client
import io
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field

BLOCK = 4 * 1024 * 1024


@dataclass
class RangeStats:
    requests: int = 0
    bytes_fetched: int = 0
    retries: int = 0
    seconds: float = 0.0
    log: list = field(default_factory=list)


class RangeFile(io.RawIOBase):
    """A read-only, seekable file over `url` using HTTP Range requests (the server must send `Accept-Ranges: bytes`).

    `fetch_limit` stops the process from downloading more than that many bytes in total (a safety cap for tests): reaching it raises `RuntimeError` instead of continuing.
    `retries` / `backoff` govern the retry of a failed block request."""

    def __init__(self, url: str, block: int = BLOCK, retries: int = 5, backoff: float = 1.0, timeout: float = 60.0, fetch_limit: int | None = None, headers: dict | None = None):
        self.url, self.block, self.retries, self.backoff, self.timeout, self.fetch_limit = url, block, retries, backoff, timeout, fetch_limit
        self.headers = headers or {}
        self.stats = RangeStats()
        self._pos = 0
        self._cache_start, self._cache = 0, b""
        head = urllib.request.Request(url, method="HEAD", headers=self.headers)
        with urllib.request.urlopen(head, timeout=timeout) as r:
            self.size = int(r.headers["Content-Length"])
            self.etag, self.last_modified = r.headers.get("ETag"), r.headers.get("Last-Modified")
            if r.headers.get("Accept-Ranges", "").lower() != "bytes":
                raise RuntimeError(f"{url} does not advertise Accept-Ranges: bytes: it cannot be streamed block by block")

    # ---------------------------------------------------------------- file protocol
    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self._pos

    def seek(self, offset: int, whence: int = 0) -> int:
        self._pos = {0: offset, 1: self._pos + offset, 2: self.size + offset}[whence]
        return self._pos

    def read(self, n: int = -1) -> bytes:
        if n is None or n < 0:
            n = self.size - self._pos
        end = min(self._pos + n, self.size)
        out = bytearray()
        while self._pos < end:
            if not (self._cache_start <= self._pos < self._cache_start + len(self._cache)):
                self._fill(self._pos, max(self.block, 1))
            lo = self._pos - self._cache_start
            take = self._cache[lo:lo + (end - self._pos)]
            out += take
            self._pos += len(take)
        return bytes(out)

    def readinto(self, b) -> int:
        data = self.read(len(b))
        b[:len(data)] = data
        return len(data)

    # ---------------------------------------------------------------- one block, with retries
    def _fill(self, start: int, length: int) -> None:
        end = min(start + length, self.size) - 1
        if self.fetch_limit is not None and self.stats.bytes_fetched + (end - start + 1) > self.fetch_limit:
            raise RuntimeError(f"fetch limit of {self.fetch_limit} bytes reached (fetched {self.stats.bytes_fetched}): stopping on purpose")
        delay = self.backoff
        for attempt in range(self.retries + 1):
            t0 = time.time()
            try:
                req = urllib.request.Request(self.url, headers={**self.headers, "Range": f"bytes={start}-{end}"})
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    if r.status != 206:
                        raise RuntimeError(f"expected HTTP 206 for a range request, got {r.status}")
                    data = r.read()
                if len(data) != end - start + 1:
                    raise urllib.error.URLError(f"short read: {len(data)} of {end - start + 1} bytes")
                self.stats.requests += 1
                self.stats.bytes_fetched += len(data)
                self.stats.seconds += time.time() - t0
                self._cache_start, self._cache = start, data
                return
            except (urllib.error.URLError, http.client.HTTPException, ConnectionError, TimeoutError, OSError) as exc:      # HTTPException: IncompleteRead (a dropped connection) and friends
                self.stats.retries += 1
                self.stats.log.append(f"range {start}-{end} attempt {attempt + 1}: {type(exc).__name__}: {exc}")
                if attempt == self.retries:
                    raise
                time.sleep(delay)
                delay *= 2
