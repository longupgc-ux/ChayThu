"""Serve ChayThu and synchronize complete Northern lottery draws."""
import argparse
import csv
import io
import json
import os
import re
from datetime import date, datetime, timezone
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Lock
from time import monotonic
from urllib.error import URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

SOURCE = "https://hethongxoso.com/so-ket-qua-xsmb-300-ngay.html"
HISTORY_SOURCE = "https://raw.githubusercontent.com/khiemdoan/vietnam-lottery-xsmb-analysis/refs/heads/main/data/xsmb.csv"
TIERS = ("hx-db", *(f"hx-g{i}" for i in range(1, 8)))
COUNTS = (1, 1, 2, 6, 4, 6, 3, 4)
WIDTHS = (5, 5, 5, 5, 4, 4, 3, 2)
ROOT = Path(__file__).resolve().parent
SAVED_RESULTS = ROOT / "data" / "last-results.json"
CACHE_SECONDS = 300
RETRY_SECONDS = 30
MAX_BYTES = 3_000_000
WINDOW_SIZE = 100
HOLDOUT_SIZE = 1000
CUTOFF_KY = 5
HISTORY_SIZE = WINDOW_SIZE + HOLDOUT_SIZE + CUTOFF_KY - 1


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


class ArchiveParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.history = {}
        self.table = False
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table = "hx-tbl" in (dict(attrs).get("class") or "").split()
        if self.table and tag == "tr":
            self.row = []
        if self.row is not None and tag == "td":
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None:
            self.row.append("".join(self.cell).strip())
            self.cell = None
        if tag == "tr" and self.row is not None:
            if len(self.row) == 4:
                self.add_draw(*self.row)
            self.row = None
        if tag == "table":
            self.table = False
            self.row = None
            self.cell = None

    def add_draw(self, label, special, first, values):
        match = re.search(r"[0-9]{2}/[0-9]{2}/[0-9]{4}$", label)
        tails = values.split()
        if not match or len(tails) != sum(COUNTS) or not all(
            re.fullmatch(r"[0-9]{2}", tail) for tail in tails
        ):
            return
        if not all(re.fullmatch(r"[0-9]{5}", number) for number in (special, first)):
            return
        if tails[:2] != [special[-2:], first[-2:]]:
            return
        try:
            day = datetime.strptime(match[0], "%d/%m/%Y").date().isoformat()
        except ValueError:
            return
        self.history[day] = {"date": day, "tails": tails, "special": special[-2:]}


def parse_csv_draws(payload):
    """Read every complete draw from the CSV archive, restoring leading zeroes."""
    columns = ("special", "prize1", *(
        f"prize{tier}_{index}"
        for tier, count in enumerate(COUNTS[2:], start=2)
        for index in range(1, count + 1)
    ))
    widths = tuple(width for count, width in zip(COUNTS, WIDTHS) for _ in range(count))
    reader = csv.DictReader(io.StringIO(payload))
    if not reader.fieldnames or not {"date", *columns}.issubset(reader.fieldnames):
        raise ValueError("Kho CSV thiếu các cột kết quả.")
    draws = {}
    for row in reader:
        day = date.fromisoformat(row["date"]).isoformat()
        numbers = [row[column] or "" for column in columns]
        if day in draws or not all(
            re.fullmatch(rf"[0-9]{{1,{width}}}", number)
            for number, width in zip(numbers, widths)
        ):
            raise ValueError(f"Kho CSV có kỳ trùng hoặc sai định dạng: {day}.")
        padded = iter(number.zfill(width) for number, width in zip(numbers, widths))
        draws[day] = {"date": day, "prizes": [[next(padded) for _ in range(count)] for count in COUNTS]}
    return draws


def tail_row(draw):
    tails = [number[-2:] for tier in draw["prizes"] for number in tier]
    return {"date": draw["date"], "tails": tails, "special": tails[0]}


def parse_csv_history(payload):
    return {day: tail_row(draw) for day, draw in parse_csv_draws(payload).items()}


def results_from_archive(archived_draws):
    """Build draws and history from the CSV alone when the results page is unavailable."""
    ordered = sorted(archived_draws.values(), key=lambda draw: draw["date"])[-HISTORY_SIZE:]
    if len(ordered) != HISTORY_SIZE:
        raise ValueError("Kho CSV chưa có đủ lịch sử để kiểm thử đúng cửa sổ.")
    return ordered[-WINDOW_SIZE:], [tail_row(draw) for draw in ordered]


def merge_history(current, archived):
    oldest = min(current)
    overlap_end = min(max(current), max(archived, default=""))
    current_overlap = {day for day in current if day <= overlap_end}
    archive_overlap = {day for day in archived if oldest <= day <= overlap_end}
    if not current_overlap or current_overlap != archive_overlap:
        raise ValueError("Không nối được hai nguồn theo cùng lịch mở thưởng.")
    for day in current_overlap:
        if current[day] != archived[day]:
            raise ValueError(f"Hai nguồn có kết quả khác nhau ở kỳ {day}.")
    current.update({day: row for day, row in archived.items() if day < oldest})


def parse_results(html, archived=None):
    detailed = ResultsParser()
    archive = ArchiveParser()
    for parser in (detailed, archive):
        parser.feed(html)
        parser.close()
    draws = sorted(detailed.draws.values(), key=lambda draw: draw["date"])[-WINDOW_SIZE:]
    if len(draws) < WINDOW_SIZE:
        raise ValueError(f"Nguồn chỉ trả về {len(draws)} kỳ đầy đủ.")
    history = archive.history
    for draw in draws:
        history[draw["date"]] = tail_row(draw)
    if archived is not None:
        merge_history(history, archived)
    ordered = sorted(history.values(), key=lambda entry: entry["date"])[-HISTORY_SIZE:]
    if len(ordered) != HISTORY_SIZE or any(
        row["date"] != draw["date"] for row, draw in zip(ordered[-WINDOW_SIZE:], draws)
    ):
        raise ValueError("Nguồn chưa có đủ lịch sử để kiểm thử đúng cửa sổ.")
    return draws, ordered


def fetch_text(url):
    request = Request(url, headers={"User-Agent": "ChayThu/1.0 (lottery results dashboard)"})
    with urlopen(request, timeout=12) as response:
        payload = response.read(MAX_BYTES + 1)
        if len(payload) > MAX_BYTES:
            raise ValueError("Trang kết quả vượt quá giới hạn dung lượng.")
        return payload.decode(response.headers.get_content_charset() or "utf-8")


def fetch_results(saved=None):
    """Combine both sources; if one fails, fall back to the other or to the saved copy."""
    archived_draws = archive_error = None
    try:
        archived_draws = parse_csv_draws(fetch_text(HISTORY_SOURCE))
    except (URLError, OSError, ValueError) as error:
        archive_error = error
    try:
        page = fetch_text(SOURCE)
        notice = ""
        if archived_draws is not None:
            archived = {day: tail_row(draw) for day, draw in archived_draws.items()}
        elif saved:
            archived = {row["date"]: row for row in saved["history"]}
            notice = "Kho lịch sử CSV tạm không tải được, các kỳ cũ lấy từ bản đã lưu."
        else:
            raise archive_error
        draws, history = parse_results(page, archived)
        source = SOURCE
    except (URLError, OSError, ValueError) as error:
        if archived_draws is None:
            raise
        print(f"Trang kết quả lỗi, chuyển sang kho CSV: {error}", flush=True)
        draws, history = results_from_archive(archived_draws)
        notice = "Trang kết quả XSMB tạm không tải được, dữ liệu lấy từ kho lịch sử CSV."
        source = HISTORY_SOURCE
    return {"draws": draws, "history": history, "notice": notice,
            "fetchedAt": datetime.now(timezone.utc).isoformat(), "source": source}


def load_saved():
    try:
        saved = json.loads(SAVED_RESULTS.read_text(encoding="utf-8"))
        if len(saved["draws"]) == WINDOW_SIZE and len(saved["history"]) == HISTORY_SIZE:
            return saved
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return None


def save_results(result):
    try:
        SAVED_RESULTS.parent.mkdir(exist_ok=True)
        temporary = SAVED_RESULTS.with_suffix(".tmp")
        temporary.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
        os.replace(temporary, SAVED_RESULTS)
    except OSError as error:
        print(f"Không lưu được bản dữ liệu: {error}", flush=True)


class ResultsCache:
    def __init__(self):
        self.data = load_saved()
        self.refresh_at = 0
        self.stale = self.data is not None
        self.lock = Lock()

    def get(self):
        with self.lock:
            if monotonic() >= self.refresh_at:
                try:
                    result = fetch_results(self.data)
                    if self.data and result["draws"][-1]["date"] < self.data["draws"][-1]["date"]:
                        raise ValueError("Nguồn đang trả về kỳ cũ hơn dữ liệu đã lưu.")
                    self.data = result
                    save_results(result)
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
