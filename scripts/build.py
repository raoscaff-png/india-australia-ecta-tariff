#!/usr/bin/env python3
"""Build the India and Australia ECTA tariff dataset from the official schedules.

Source: Department of Foreign Affairs and Trade website - www.dfat.gov.au (CC BY 4.0).
Reads the table cells of the Word files directly from their XML. Standard library only.
"""
import csv, hashlib, re, sys, zipfile
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent.parent
SRC, OUT = ROOT / "source", ROOT / "data"
INDIA = SRC / "aiecta-02a-in-2-tariff-commitments-schedule-of-india.docx"
AUSTRALIA = SRC / "aiecta-02a-au-2-tariff-commitments-schedule-of-australia.docx"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# Section 2A of each Party, notes on "year": year 1 ran from entry into force to
# 31 December 2022, and year N starts on 1 January of 2021+N. Cuts are equal annual
# instalments, the first on entry into force, so N instalments finish at the start of year N.
ENTRY_INTO_FORCE = "2022-12-29"
year = lambda n: ENTRY_INTO_FORCE if n == 1 else f"{2021 + n}-01-01"
INDIA_FIELDS = ["s_no", "hs8", "description", "customs_duty", "aidc", "staging", "treatment", "condition"]


def rows(path):
    root = ElementTree.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
    for tr in root.iter(W + "tr"):
        cells = []
        for tc in tr.findall(W + "tc"):
            paras = ("".join((t.text or "") if t.tag == W + "t" else " " for t in p.iter()
                             if t.tag in (W + "t", W + "br", W + "tab")) for p in tc.iter(W + "p"))
            cells.append(re.sub(r"\s+", " ", " ".join(paras)).strip())
        yield cells


def india_outcome(r):
    staging, treatment, condition = r["staging"], r["treatment"], r["condition"]
    if treatment == "EL":
        return "excluded from any commitment", ""
    if treatment == "T+R":
        return "50% of the MFN duty, within an annual quota", ""
    if treatment == "T+E":
        return "duty free, within an annual quota", ""
    if treatment == "R+C":
        return "reduced by price band, see wine-appendix.csv", ""
    date = ENTRY_INTO_FORCE if staging == "EIF" else year(int(staging))
    if treatment == "R":
        return re.search(r"final duty ([\d.]+%)$", condition, re.I).group(1), date
    if treatment in ("E", "E+C"):
        return "duty free, only for the goods named in condition" if condition else "duty free", date
    raise ValueError(f"line {r['s_no']}: treatment {treatment!r}")


def parse_india():
    lines, wine, heading, code4 = [], [], "", ""
    for c in rows(INDIA):
        if len(c) == 8 and c[0].isdigit():
            r = dict(zip(INDIA_FIELDS, c))
            r["hs8"] = r["hs8"].zfill(8)  # the source drops the first zero
            r["heading"] = heading if r["hs8"][:4] == code4 else ""
            numeric = all(re.fullmatch(r"[\d.]+", x) for x in (r["customs_duty"], r["aidc"] or "0"))
            r["base_rate"] = f"{float(r['customs_duty']) + float(r['aidc'] or 0):g}" if numeric else ""
            r["end_treatment"], r["end_date"] = india_outcome(r)
            r["source_doc"] = INDIA.name
            lines.append(r)
        elif len(c) == 8 and c[1].isdigit() and len(c[1]) in (3, 4):
            code4, heading = c[1].zfill(4), c[2]
        elif len(c) == 14 and "CIF" in c[1] and c[2].endswith("%"):
            steps = ["existing duty", "entry into force", *(f"year {n}" for n in range(1, 11))]
            wine += [{"cif_value_usd_750ml": c[1], "step": s, "duty": d, "source_doc": INDIA.name}
                     for s, d in zip(steps, c[2:])]
    return lines, wine


def parse_australia():
    out, heading, code4 = [], "", ""
    for c in rows(AUSTRALIA):
        if len(c) != 4 or c[0].startswith("HS"):
            continue
        if re.fullmatch(r"\d{4}\.\d\d\.\d\d", c[0]) and c[3]:
            out.append({"hs8": c[0], "heading": heading if c[0][:4] == code4 else c[1],  # a heading with one line prints once
                        "description": c[1],
                        "base_rate": c[2], "staging": c[3], "end_treatment": "duty free",
                        "end_date": {"A": ENTRY_INTO_FORCE, "B5": year(5)}[c[3]], "source_doc": AUSTRALIA.name})
        elif re.fullmatch(r"\d{4}", c[0]):
            code4, heading = c[0], c[1]
    return out


def write(name, fields, data):
    with open(OUT / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(data)


def main():
    OUT.mkdir(exist_ok=True)
    india, wine = parse_india()
    australia = parse_australia()
    write("india-schedule.csv", ["s_no", "hs8", "heading", "description", "customs_duty", "aidc", "base_rate", "staging",
                                 "treatment", "condition", "end_treatment", "end_date", "source_doc"], india)
    write("australia-schedule.csv", ["hs8", "heading", "description", "base_rate", "staging", "end_treatment", "end_date",
                                     "source_doc"], australia)
    write("wine-appendix.csv", ["cif_value_usd_750ml", "step", "duty", "source_doc"], wine)
    with open(OUT / "source-files.sha256", "w") as fh:
        for p in sorted(SRC.glob("aiecta-*")):
            fh.write(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  source/{p.name}\n")
    print(f"India {len(india)} lines, Australia {len(australia)} lines, wine appendix {len(wine)} rows")


if __name__ == "__main__":
    sys.exit(main())
