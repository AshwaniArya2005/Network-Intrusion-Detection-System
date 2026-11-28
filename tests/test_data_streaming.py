"""Streaming a remote zip with range requests (src/data_streaming.py), against a local server with Range support and injected faults."""
import zipfile

import numpy as np
import pytest

from src.data_streaming import RangeFile
from tests.range_server import RangeServer, make_zip

rng = np.random.default_rng(0)
CSV = ("a,b,c\n" + "\n".join(f"{i},{rng.integers(0, 10**6)},{rng.random():.6f}" for i in range(60000))).encode()      # about 1.3 MB of text
OTHER = b"x,y\n" + b"1,2\n" * 5000
PAYLOAD = make_zip({"day1.csv": CSV, "day2.csv": OTHER})


def test_random_reads_equal_the_payload_and_only_needed_blocks_are_fetched():
    with RangeServer(PAYLOAD) as srv, RangeFile(srv.url, block=4096) as f:
        assert f.size == len(PAYLOAD) and f.etag == '"test-etag"'
        for a, n in ((0, 10), (len(PAYLOAD) - 30, 30), (5000, 9000), (123, 1)):
            f.seek(a)
            assert f.read(n) == PAYLOAD[a:a + n]
        assert f.stats.bytes_fetched < 8 * 4096                                   # a few blocks, not the file


def test_zipfile_lists_entries_and_streams_one_without_fetching_the_rest():
    big = make_zip({"first.csv": CSV, "second.csv": bytes(rng.integers(0, 256, 3_000_000, dtype=np.uint8))})       # the second entry is incompressible
    with RangeServer(big) as srv, RangeFile(srv.url, block=64 * 1024) as f, zipfile.ZipFile(f) as zf:
        assert [i.filename for i in zf.infolist()] == ["first.csv", "second.csv"]
        before = f.stats.bytes_fetched
        with zf.open("first.csv") as fh:
            head = fh.read(1000)                                                   # only the start of the first entry
        assert head == CSV[:1000] and f.stats.bytes_fetched - before < 400 * 1024
        assert f.stats.bytes_fetched < len(big) / 4                                # the 3 MB entry was not downloaded


def test_a_complete_read_checks_the_crc_and_a_corrupted_byte_is_detected():
    with RangeServer(PAYLOAD) as srv, RangeFile(srv.url) as f, zipfile.ZipFile(f) as zf:
        assert zf.read("day1.csv") == CSV                                          # complete read: CRC-32 verified by zipfile
    bad = bytearray(PAYLOAD)
    bad[400] ^= 0xFF                                                               # inside the first entry's data
    with RangeServer(bytes(bad)) as srv, RangeFile(srv.url) as f, zipfile.ZipFile(f) as zf:
        with pytest.raises(Exception) as exc:
            zf.read("day1.csv")
        assert exc.type.__name__ in ("BadZipFile", "error")                        # CRC mismatch or an invalid deflate stream: never silently accepted


def test_failed_and_truncated_block_requests_are_retried_at_the_same_offset():
    with RangeServer(PAYLOAD, fail_first=2, truncate_first=1) as srv, RangeFile(srv.url, backoff=0.01) as f, zipfile.ZipFile(f) as zf:
        assert zf.read("day2.csv") == OTHER
        assert f.stats.retries >= 3 and any("503" in line or "short read" in line or "IncompleteRead" in line for line in f.stats.log)
    with RangeServer(PAYLOAD, fail_first=100) as srv, RangeFile(srv.url, retries=2, backoff=0.01) as f:
        with pytest.raises(Exception):
            f.read(10)


def test_fetch_limit_and_missing_range_support_stop_the_download():
    with RangeServer(PAYLOAD) as srv, RangeFile(srv.url, block=4096, fetch_limit=10_000) as f:
        f.seek(0)
        with pytest.raises(RuntimeError, match="fetch limit"):
            f.read(len(PAYLOAD))
    with RangeServer(PAYLOAD, ranges=False) as srv:
        with pytest.raises(RuntimeError, match="Accept-Ranges"):
            RangeFile(srv.url)
