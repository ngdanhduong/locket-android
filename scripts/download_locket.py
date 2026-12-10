"""Multi-threaded downloader for clean Locket Widget XAPK with size and ZIP CRC validation."""

import concurrent.futures
import os
import sys
import time
import urllib.error
import urllib.request
import zipfile

DEFAULT_URL = "https://d.apkpure.net/b/XAPK/com.locket.Locket?version=latest"
DEFAULT_OUT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "apk",
    "Locket_1.247.3.xapk",
)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def download_xapk(url: str = DEFAULT_URL, out_path: str = DEFAULT_OUT, workers: int = 16) -> None:
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    opener = urllib.request.build_opener(_NoRedirect)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    cdn = None
    try:
        opener.open(req, timeout=20)
    except urllib.error.HTTPError as exc:
        cdn = exc.headers.get("Location")

    if not cdn:
        raise RuntimeError(f"Could not resolve direct CDN redirect from {url}")

    head = urllib.request.Request(cdn, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(head, timeout=20) as resp:
        total = int(resp.headers["Content-Length"])

    print(f"Resolved CDN target ({total} bytes), downloading with {workers} workers...", flush=True)
    chunk = (total + workers - 1) // workers
    ranges = [(i, i * chunk, min(total - 1, (i + 1) * chunk - 1)) for i in range(workers)]

    def fetch_part(idx: int, start: int, end: int) -> tuple[int, int]:
        part_path = f"{out_path}.part{idx}"
        expected = end - start + 1
        for attempt in range(5):
            try:
                part_req = urllib.request.Request(
                    cdn,
                    headers={"User-Agent": "Mozilla/5.0", "Range": f"bytes={start}-{end}"},
                )
                with urllib.request.urlopen(part_req, timeout=90) as resp:
                    data = resp.read()
                if len(data) != expected:
                    raise IOError(f"Part {idx} incomplete: {len(data)} != {expected}")
                with open(part_path, "wb") as pf:
                    pf.write(data)
                return idx, len(data)
            except Exception:
                if attempt == 4:
                    raise
                time.sleep(1.5)
        raise RuntimeError(f"Part {idx} failed")

    t0 = time.time()
    done_bytes = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(fetch_part, i, s, e) for i, s, e in ranges]
        for fut in concurrent.futures.as_completed(futures):
            idx, nbytes = fut.result()
            done_bytes += nbytes
            rate_kbps = done_bytes / max(0.01, time.time() - t0) / 1024.0
            print(
                f"Part {idx:02d} done ({done_bytes / 1048576:.1f}/{total / 1048576:.1f} MB, {rate_kbps:.0f} KB/s)",
                flush=True,
            )

    with open(out_path, "wb") as fout:
        for i, _, _ in ranges:
            part_path = f"{out_path}.part{i}"
            with open(part_path, "rb") as pf:
                fout.write(pf.read())
            os.remove(part_path)

    actual = os.path.getsize(out_path)
    if actual != total:
        raise RuntimeError(f"Downloaded size mismatch: {actual} != {total}")

    with zipfile.ZipFile(out_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"Corrupted ZIP entry: {bad}")
        print(f"Verified ZIP integrity OK ({len(zf.namelist())} entries): {zf.namelist()}", flush=True)


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT
    download_xapk(out_path=target)
