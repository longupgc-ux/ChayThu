"""Serve ChayThu and synchronize complete Northern lottery draws."""
import argparse
import json
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from time import monotonic
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

SOURCE = "https://hethongxoso.com/so-ket-qua-xsmb-100-ngay.html"
TIERS = ("hx-db", *(f"hx-g{i}" for i in range(1, 8)))
COUNTS = (1, 1, 2, 6, 4, 6, 3, 4)
WIDTHS = (5, 5, 5, 5, 4, 4, 3, 2)
ROOT = Path(__file__).resolve().parent
CACHE_SECONDS = 300
RETRY_SECONDS = 30
MAX_BYTES = 3_000_000
WINDOW_SIZE = 100
HOLDOUT_SIZE = 5
MAX_LOOKBACK_DAYS = 15


class ResultsParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.draws = {}
        self.draw_date = None
        self.tier = None

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        classes = (fields.get("class") or "").split()
        if tag == "table" and "hx-kq-mb" in classes:
            self.draw_date = fields.get("data-date")
            self.prizes = [[] for _ in TIERS]
        if self.draw_date is None:
            return
        if tag == "tr":
            self.tier = next((i for i, name in enumerate(TIERS) if name in classes), None)
        if tag == "span" and self.tier is not None and "hx-n" in classes:
            self.prizes[self.tier].append(fields.get("data-v") or "")

    def handle_endtag(self, tag):
        if tag == "tr":
            self.tier = None
        if tag == "table" and self.draw_date is not None:
            try:
                iso = date.fromisoformat(self.draw_date).isoformat()
            except ValueError:
                iso = None
            valid = all(
                len(numbers) == count and all(re.fullmatch(f"[0-9]{{{width}}}", n) for n in numbers)
                for numbers, count, width in zip(self.prizes, COUNTS, WIDTHS)
            )
            if iso and valid:
                self.draws[iso] = {"date": iso, "prizes": self.prizes}
            self.draw_date = None
            self.tier = None


def parse_results(html):
    parser = ResultsParser()
    parser.feed(html)
    parser.close()
    return parser.draws


def fetch_page(url):
    request = Request(url, headers={"User-Agent": "ChayThu/1.0 (lottery results dashboard)"})
    with urlopen(request, timeout=12) as response:
        payload = response.read(MAX_BYTES + 1)
        if len(payload) > MAX_BYTES:
            raise ValueError("Trang kết quả vượt quá giới hạn dung lượng.")
        return parse_results(payload.decode(response.headers.get_content_charset() or "utf-8"))


def fetch_draw(day):
    url = f"https://hethongxoso.com/xsmb-{day:%d-%m-%Y}.html"
    try:
        return fetch_page(url).get(day.isoformat())
    except HTTPError as error:
        if error.code == 404:
            return None
        raise


def fetch_results():
    newest = fetch_page(SOURCE)
    if len(newest) < WINDOW_SIZE:
        raise ValueError(f"Nguồn chỉ trả về {len(newest)} kỳ đầy đủ.")
    latest_dates = sorted(newest)[-WINDOW_SIZE:]
    oldest = date.fromisoformat(latest_dates[0])
    older = []
    with ThreadPoolExecutor(max_workers=HOLDOUT_SIZE) as executor:
        for offset in range(1, MAX_LOOKBACK_DAYS + 1, HOLDOUT_SIZE):
            days = [oldest - timedelta(days=i) for i in range(offset, offset + HOLDOUT_SIZE)]
            older.extend(draw for draw in executor.map(fetch_draw, days) if draw)
            if len(older) >= HOLDOUT_SIZE:
                break
    if len(older) < HOLDOUT_SIZE:
        raise ValueError("Nguồn chưa có đủ 5 kỳ bổ sung cho kiểm thử.")
    draws = list(reversed(older[:HOLDOUT_SIZE])) + [newest[day] for day in latest_dates]
    return {"draws": draws, "fetchedAt": datetime.now(timezone.utc).isoformat(), "source": SOURCE}


class ResultsCache:
    def __init__(self):
        self.data = None
        self.refresh_at = 0
        self.stale = False
        self.lock = Lock()

    def get(self):
        with self.lock:
            if monotonic() >= self.refresh_at:
                try:
                    result = fetch_results()
                    if self.data and result["draws"][-1]["date"] < self.data["draws"][-1]["date"]:
                        raise ValueError("Nguồn đang trả về kỳ cũ hơn dữ liệu đã lưu.")
                    self.data = result
                    self.refresh_at = monotonic() + CACHE_SECONDS
                    self.stale = False
                except (URLError, OSError, ValueError) as error:
                    print(f"Không đồng bộ được kết quả: {error}", flush=True)
                    self.refresh_at = monotonic() + RETRY_SECONDS
                    self.stale = True
            return {**self.data, "stale": self.stale} if self.data else None


CACHE = ResultsCache()


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, mime, payload):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path in {"/", "/index.html"}:
            self.respond(200, "text/html; charset=utf-8", (ROOT / "index.html").read_bytes())
        elif path == "/api/results":
            result = CACHE.get()
            body = result or {"error": "Chưa tải được dữ liệu dự báo và kiểm thử từ nguồn. Vui lòng thử lại."}
            self.respond(200 if result else 503, "application/json; charset=utf-8",
                         json.dumps(body, ensure_ascii=False).encode())
        else:
            self.send_error(404)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=3000)
    parser.add_argument("--host", default="0.0.0.0")
    args = parser.parse_args()
    with ThreadingHTTPServer((args.host, args.port), Handler) as server:
        print(f"ChayThu đang nghe tại cổng {args.port}.", flush=True)
        server.serve_forever()
