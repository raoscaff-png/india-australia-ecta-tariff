#!/usr/bin/env python3
"""Compare India's schedule with DFAT's separate PDF edition (needs pdftotext).

Sorts every word of the PDF into the printed columns by its position, then compares
each column's full text, in order, with the Word file's rows. Spacing and case are
ignored. The PDF cuts the long duty text on vehicle lines at the foot of the page, so on
those lines the PDF must match for as far as it goes. crosscheck.py ties the CSV to the
Word file's rows.
"""
import html, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from os.path import commonprefix

from build import INDIA, INDIA_FIELDS, rows

PDF, PAGES = INDIA.with_suffix(".pdf"), 885
# descriptions where the two editions differ by one hyphen, by the code as printed
HYPHEN = {"29189920", "39159030", "70191900", "84715000", "3301", "7216", "8442"}
EDGES = (40, 80, 126, 286.5, 327, 356, 417, 500, 620)
HEADER_BOTTOM, FOOTER_TOP = 122, 755
WORD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
norm = lambda s: re.sub(r"\s", "", s).lower()


def read(first, step=111):
    out = subprocess.run(["pdftotext", "-bbox", "-remove-hyphens", "none", "-f", str(first), "-l", str(min(first + step - 1, PAGES)), str(PDF), "-"],
                         capture_output=True, text=True, check=True).stdout
    pages = []
    for n, page in enumerate(out.split("<page ")[1:], first):
        # page 1 carries the title, and its table sits 6.5 points further left
        top, left = (157, 6.5) if n == 1 else (HEADER_BOTTOM, 0)
        cols = [[] for _ in INDIA_FIELDS]
        for x0, y0, x1, y1, t in WORD.findall(page):
            x, y = (float(x0) + float(x1)) / 2 + left, (float(y0) + float(y1)) / 2
            if top < y < FOOTER_TOP:
                i = next(i for i, b in enumerate(EDGES[1:]) if x < b)
                cols[i].append((y, float(x0), html.unescape(t)))
        text = []
        for c in cols:
            lines, at = [], None
            for y, x, t in sorted(c):
                if at is None or y - at > 4:
                    lines.append([])
                    at = y
                lines[-1].append((x, t))
            text.append(norm("".join(t for line in lines for _, t in sorted(line))))
        pages.append(text)
    return pages


def main():
    with ThreadPoolExecutor(6) as ex:
        pages = [p for part in ex.map(read, range(1, PAGES + 1, 111)) for p in part]
    table = [r for r in rows(INDIA) if len(r) == 8 and r[1].isdigit()]
    bad = 0
    for i, name in enumerate(INDIA_FIELDS):
        pdf, at, cut, hyphens, fault = "".join(p[i] for p in pages), 0, 0, 0, None
        for r in table:
            cell = norm(r[i])
            if name == "description" and r[1] in HYPHEN:
                # match around hyphens on this cell only, and require exactly one to differ
                end = at
                for ch in cell.replace("-", ""):
                    while pdf[end:end + 1] == "-":
                        end += 1
                    end += pdf[end:end + 1] == ch
                got = pdf[at:end]
                if got.replace("-", "") == cell.replace("-", "") and abs(len(got) - len(cell)) == 1:
                    cell, hyphens = got, hyphens + 1
            if not pdf.startswith(cell, at):
                same = len(commonprefix([cell, pdf[at:at + len(cell)]]))
                if not (name == "customs_duty" and "BCD" in r[i] and same >= 150):
                    fault = f"line {r[0] or r[1]}: {cell[:60]!r} against {pdf[at:at + 60]!r}"
                    break
                cell, cut = cell[:same], cut + 1
            at += len(cell)
        if not fault and at != len(pdf):
            fault = f"PDF has more text: {pdf[at:at + 60]!r}"
        bad += bool(fault)
        print(f"FAIL {name}: {fault}" if fault else f"ok   {name}: {at} characters match in order" + (f"; {cut} vehicle lines cut short in the PDF" if cut else "") + (f"; {hyphens} listed cells differ by one hyphen" if hyphens else ""))
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
