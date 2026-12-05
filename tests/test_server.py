"""Check that local source markup becomes current draws and chronological history."""
import unittest
from datetime import date, timedelta
from unittest import mock
from urllib.error import URLError

import server
from server import merge_history, parse_csv_history, parse_results


COUNTS = (1, 1, 2, 6, 4, 6, 3, 4)
WIDTHS = (5, 5, 5, 5, 4, 4, 3, 2)
TOTAL_DAYS = 1104
DETAIL_DAYS = 100


def day(index):
    # A gap confirms the parser does not invent calendar-day results.
    return date(2026, 1, 1) + timedelta(days=index + (index >= 30))


def prizes(index):
    tails = [f"{(index * 7 + position) % 100:02d}" for position in range(27)]
    tiers = []
    offset = 0
    for count, width in zip(COUNTS, WIDTHS):
        tiers.append([tail.zfill(width) for tail in tails[offset:offset + count]])
        offset += count
    return tiers


def detailed_table(index):
    rows = []
    for tier, numbers in enumerate(prizes(index)):
        name = f"g{tier}" if tier else "db"
        cells = "".join(f'<span class="hx-n" data-v="{number}">{number}</span>' for number in numbers)
        rows.append(f'<tr class="hx-{name}"><td>{cells}</td></tr>')
    return f'<table class="hx-kq hx-kq-mb" data-date="{day(index).isoformat()}">{"".join(rows)}</table>'


def archive_row(index):
    tiers = prizes(index)
    tail_text = " ".join(number[-2:] for tier in tiers for number in tier)
    label = day(index).strftime("%d/%m/%Y")
    return f"<tr><td>Kỳ quay <a>{label}</a></td><td>{tiers[0][0]}</td><td>{tiers[1][0]}</td><td>{tail_text}</td></tr>"


def source_html(archive_indices=None, detailed_indices=None, extra_archive=""):
    if archive_indices is None:
        archive_indices = reversed(range(TOTAL_DAYS))
    if detailed_indices is None:
        detailed_indices = reversed(range(TOTAL_DAYS - DETAIL_DAYS, TOTAL_DAYS))
    archive = "".join(archive_row(i) for i in archive_indices)
    detailed = "".join(detailed_table(i) for i in detailed_indices)
    return detailed + f'<table class="hx-tbl">{archive}{extra_archive}</table>'


class ResultsParserTests(unittest.TestCase):
    def test_both_views_preserve_unique_dates_and_leading_zeroes(self):
        draws, history = parse_results(source_html(extra_archive=archive_row(0)))
        self.assertEqual([row["date"] for row in history],
                         [day(i).isoformat() for i in range(TOTAL_DAYS)])
        self.assertEqual([draw["date"] for draw in draws],
                         [day(i).isoformat() for i in range(TOTAL_DAYS - DETAIL_DAYS, TOTAL_DAYS)])
        for index, row in enumerate(history):
            expected = prizes(index)
            self.assertEqual(row["tails"], [number[-2:] for tier in expected for number in tier])
            self.assertEqual(row["special"], expected[0][0][-2:])
        self.assertEqual(history[0]["special"], "00")
        self.assertEqual(draws[0]["prizes"], prizes(TOTAL_DAYS - DETAIL_DAYS))

    def test_detailed_result_precedes_archive_duplicate(self):
        index = TOTAL_DAYS - 1
        special = prizes(index)[0][0]
        conflicting = archive_row(index).replace(f"<td>{special}</td>", "<td>00099</td>", 1)
        conflicting = conflicting.replace(f"<td>{special[-2:]} ", "<td>99 ", 1)
        _, history = parse_results(source_html(extra_archive=conflicting))
        self.assertEqual(history[-1]["special"], prizes(index)[0][0][-2:])

    def test_csv_archive_and_overlap(self):
        header = ["date", "special", "prize1"] + [
            f"prize{tier}_{slot}"
            for tier, count in enumerate(COUNTS[2:], start=2)
            for slot in range(1, count + 1)
        ]
        line = ["2026-01-01", "1"] + ["0"] * 26
        archived = parse_csv_history(",".join(header) + "\n" + ",".join(line))
        self.assertEqual(archived["2026-01-01"]["tails"], ["01"] + ["00"] * 26)
        row = archived["2026-01-01"]
        older = {"date": "2025-12-31", "tails": ["00"] * 27, "special": "00"}
        current = {row["date"]: row}
        merge_history(current, {**archived, older["date"]: older})
        self.assertEqual(current[older["date"]], older)
        with self.assertRaises(ValueError):
            merge_history({row["date"]: row}, {row["date"]: {**row, "special": "99"}})

    def test_rejects_archive_missing_required_draw(self):
        with self.assertRaises(ValueError):
            parse_results(source_html(archive_indices=range(1, TOTAL_DAYS)))

    def test_rejects_incomplete_detailed_results(self):
        with self.assertRaises(ValueError):
            parse_results(source_html(detailed_indices=range(TOTAL_DAYS - DETAIL_DAYS + 1, TOTAL_DAYS)))

    def test_rejects_malformed_archive_as_missing(self):
        malformed = archive_row(0).replace("00 01 02", "00 9 02", 1)
        with self.assertRaises(ValueError):
            parse_results(source_html(archive_indices=range(1, TOTAL_DAYS), extra_archive=malformed))


def csv_text(indices=range(TOTAL_DAYS)):
    header = ["date", "special", "prize1"] + [
        f"prize{tier}_{slot}"
        for tier, count in enumerate(COUNTS[2:], start=2)
        for slot in range(1, count + 1)
    ]
    # The archive stores numbers without leading zeroes.
    lines = [",".join([day(i).isoformat()] + [str(int(n)) for tier in prizes(i) for n in tier])
             for i in indices]
    return "\n".join([",".join(header), *lines])


def fake_fetch(page=None, archive=None):
    def fetch(url):
        payload = page if url == server.SOURCE else archive
        if payload is None:
            raise URLError("offline")
        return payload
    return fetch


class FallbackTests(unittest.TestCase):
    def test_both_sources_combine_without_notice(self):
        page = source_html(archive_indices=reversed(range(TOTAL_DAYS - 300, TOTAL_DAYS)))
        with mock.patch.object(server, "fetch_text", fake_fetch(page, csv_text())):
            result = server.fetch_results()
        self.assertEqual(result["source"], server.SOURCE)
        self.assertEqual(result["notice"], "")
        self.assertEqual(len(result["history"]), TOTAL_DAYS)

    def test_results_page_down_uses_csv_with_leading_zeroes(self):
        with mock.patch.object(server, "fetch_text", fake_fetch(None, csv_text())):
            result = server.fetch_results()
        self.assertEqual(result["source"], server.HISTORY_SOURCE)
        self.assertTrue(result["notice"])
        self.assertEqual([d["prizes"] for d in result["draws"]],
                         [prizes(i) for i in range(TOTAL_DAYS - DETAIL_DAYS, TOTAL_DAYS)])
        self.assertEqual(result["history"][0]["special"], "00")

    def test_broken_results_page_uses_csv(self):
        with mock.patch.object(server, "fetch_text", fake_fetch("<html></html>", csv_text())):
            self.assertEqual(server.fetch_results()["source"], server.HISTORY_SOURCE)

    def test_csv_down_uses_saved_history(self):
        page = source_html(archive_indices=reversed(range(TOTAL_DAYS - 300, TOTAL_DAYS)))
        with mock.patch.object(server, "fetch_text", fake_fetch(page, csv_text())):
            saved = server.fetch_results()
        with mock.patch.object(server, "fetch_text", fake_fetch(page, None)):
            result = server.fetch_results(saved)
        self.assertTrue(result["notice"])
        self.assertEqual(result["history"], saved["history"])

    def test_csv_down_without_saved_copy_fails(self):
        page = source_html(archive_indices=reversed(range(TOTAL_DAYS - 300, TOTAL_DAYS)))
        with mock.patch.object(server, "fetch_text", fake_fetch(page, None)):
            with self.assertRaises((URLError, ValueError)):
                server.fetch_results()

    def test_both_sources_down_fails(self):
        with mock.patch.object(server, "fetch_text", fake_fetch(None, None)):
            with self.assertRaises(URLError):
                server.fetch_results()


if __name__ == "__main__":
    unittest.main()
