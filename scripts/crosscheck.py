#!/usr/bin/env python3
"""Compare every printed cell with a second, independent reading of the Word files.

build.py reads the XML itself. This converts each file to HTML with macOS textutil
and reads the tables from that. Every line's cells must match in order, ignoring
spacing. Exits 1 on any difference.
"""
import csv, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
squash = lambda s: re.sub(r"\s", "", s)


class Tables(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows, self.cell = [], None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.rows.append([])
        elif tag in ("td", "th"):
            self.cell = []

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.rows[-1].append(squash("".join(self.cell)))
            self.cell = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)


def read(path):
    t = Tables()
    t.feed(subprocess.run(["textutil", "-convert", "html", "-stdout", str(path)], capture_output=True, text=True, check=True).stdout)
    return t.rows


def check(name, pattern, fields, keep):
    want = [r for r in read(next((ROOT / "source").glob(pattern))) if keep(r)]
    got = [[squash(r[f]) for f in fields] for r in csv.DictReader(open(ROOT / f"data/{name}.csv", encoding="utf-8"))]
    bad = abs(len(want) - len(got))
    for a, b in zip(got, want):
        b = [b[0], b[1].zfill(8), *b[2:]] if name.startswith("india") else b
        if a != b[:len(fields)]:
            bad += 1
            if bad < 6:
                print("FAIL", name, a[:3], [(f, x[:60], y[:60]) for f, x, y in zip(fields, a, b) if x != y])
    print(f"{name}: {len(got)} rows built, {len(want)} read, {len(fields)} columns, {bad} difference(s)")
    return bad


JOBS = [
    ("india-schedule", "*in-2*.docx", ["s_no", "hs8", "description", "customs_duty", "aidc", "staging", "treatment", "condition"],
     lambda r: len(r) == 8 and r[0].isdigit()),
    ("australia-schedule", "*au-2*.docx", ["hs8", "description", "base_rate", "staging"],
     lambda r: len(r) == 4 and re.fullmatch(r"\d{4}\.\d\d\.\d\d", r[0])),
]
if __name__ == "__main__":
    with ThreadPoolExecutor(2) as ex:
        sys.exit(1 if sum(ex.map(lambda j: check(*j), JOBS)) else 0)
