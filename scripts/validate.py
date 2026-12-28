#!/usr/bin/env python3
"""Validate data/*.csv. Exits 1 on any failure. Standard library only.

The contract is pinned here, not read from the data: line counts, categories,
outcomes and dates that Section 2A defines, and the special lines by number.
"""
import csv, hashlib, re, sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
LINES, AU_LINES = 11908, 6480
DATES = {"EIF": "2022-12-29", "3": "2024-01-01", "5": "2026-01-01", "7": "2028-01-01", "10": "2031-01-01"}
COUNTS = {"EIF": 4760, "3": 196, "5": 860, "7": 2526, "10": 19, "TRQ": 7, "EL": 3540}
AU = {"A": ("2022-12-29", 6367), "B5": ("2026-01-01", 113)}
QUOTA = {613: "1.5 Lakh Tonnes", 638: "34000 Tonnes", 639: "34000 Tonnes", 681: "13700 Tonnes", 682: "13700 Tonnes",
         696: "3700 Tonnes", 5749: "3 Lakh bales"}
SHEEP, NAMED = set(range(57, 65)), {11452: "Hearing Aids", 11455: "Cochlear", 11471: "demonstrat|demonstraional"}
NO_CUT = {712, 1912}  # the schedule prints a final duty equal to the base rate on these two
SHORT_DUTIES = {638: "Rs 35 per kg", 639: "Rs 100 per kg", 1962: "Re. 1 per tonne", 1972: "Nil", 2043: "Rs.2000 Per 1000 Kwh",
                10464: "10 or 15", **{n: "6.1/7.5" for n in range(7966, 7972)}, **{n: "6.9/7.5" for n in range(7973, 7977)}}
COMPOUND = re.compile(r"^[\d.]+% or Rs.*(which ?ever is (higher|highest|lower))$")
AU_RATES = {"0%", "4%", "5%", "$1.220/kg", "5%, or, if lower, $0.45/kg TSS*"}
fails = []
load = lambda n: list(csv.DictReader(open(ROOT / f"data/{n}.csv", encoding="utf-8")))
num = lambda s: bool(re.fullmatch(r"\d+(\.\d+)?", s))

india, counts, code = load("india-schedule"), {}, ""
for n, r in enumerate(india, 1):
    at = f"India line {r['s_no']}"
    bad = lambda m: fails.append(f"{at}: {m}")
    if r["s_no"] != str(n):
        bad(f"out of sequence, expected {n}")
        break
    if not re.fullmatch(r"\d{8}", r["hs8"]):
        bad(f"HS code {r['hs8']!r} is not 8 digits")
    elif r["hs8"] <= code:
        bad(f"HS code {r['hs8']} out of order after {code}")
    code = r["hs8"]
    for k in ("heading", "description", "customs_duty", "source_doc"):
        if not r[k]:
            bad(f"empty {k}")
    s, t, c = r["staging"], r["treatment"], r["condition"]
    counts[s] = counts.get(s, 0) + 1
    if r["end_date"] != (DATES.get(s, "") if t != "R+C" else ""):
        bad(f"end_date {r['end_date']!r} does not match staging {s}")
    if r["aidc"] and not num(r["aidc"]):
        bad(f"AIDC {r['aidc']!r} is not a number")
    elif num(r["customs_duty"]):
        if not num(r["base_rate"]) or abs(float(r["customs_duty"]) + float(r["aidc"] or 0) - float(r["base_rate"])) > 1e-6:
            bad(f"base rate {r['base_rate']!r} is not customs duty plus AIDC")
    elif r["base_rate"] or not (COMPOUND.match(r["customs_duty"]) or SHORT_DUTIES.get(n) == r["customs_duty"]
                                or (r["hs8"][:4] in ("8702", "8703", "8704", "8711") and "BCD" in r["customs_duty"])):
        bad(f"duty {r['customs_duty'][:40]!r} not recognised or wrongly summed")
    if r["hs8"][:4] in ("2204", "2205"):  # wine, and vermouth, which the schedule treats alike
        want = ("10", "R+C", "reduced by price band, see wine-appendix.csv")
    elif n in QUOTA:
        want = ("TRQ", "T+E" if n == 5749 else "T+R",
                "duty free, within an annual quota" if n == 5749 else "50% of the MFN duty, within an annual quota")
        if QUOTA[n] not in c:
            bad("quota volume does not match")
    elif n in SHEEP or n in NAMED:
        want = (s, "E+C" if n in SHEEP else "E", "duty free, only for the goods named in condition")
        if not re.search("sheep meat" if n in SHEEP else NAMED[n], c):
            bad("condition does not name the goods")
    elif s == "EL":
        want = ("EL", "EL", "excluded from any commitment")
    elif t == "R":
        m = re.search(r"final duty ([\d.]+%)$", c, re.I)
        want = (s, "R", m.group(1) if m else "a final duty")
        if m and num(r["base_rate"]) and (float(m.group(1)[:-1]) >= float(r["base_rate"])) != (n in NO_CUT):
            bad(f"final duty {m.group(1)} against base rate {r['base_rate']}")
    else:
        want = (s, "E", "duty free")
        if c or s not in DATES:
            bad("unexpected condition or staging")
    if (s, t, r["end_treatment"]) != want:
        bad(f"{(s, t, r['end_treatment'])} should be {want}")
if len(india) != LINES or counts != COUNTS:
    fails.append(f"India: {len(india)} lines, staging counts {counts}; expected {LINES}, {COUNTS}")

australia, code = load("australia-schedule"), ""
for r in australia:
    at = f"Australia {r['hs8']}"
    if not re.fullmatch(r"\d{4}\.\d\d\.\d\d", r["hs8"]) or r["hs8"] <= code:
        fails.append(f"{at}: bad code, duplicate or out of order")
    code = r["hs8"]
    if r["staging"] not in AU or r["end_date"] != AU[r["staging"]][0] or r["end_treatment"] != "duty free":
        fails.append(f"{at}: outcome does not match staging {r['staging']!r}")
    if r["base_rate"] not in AU_RATES or not all(r[k] for k in ("heading", "description", "source_doc")):
        fails.append(f"{at}: base rate {r['base_rate']!r} not recognised, or an empty cell")
got = {k: sum(r["staging"] == k for r in australia) for k in AU}
if len(australia) != AU_LINES or got != {k: v[1] for k, v in AU.items()}:
    fails.append(f"Australia: {len(australia)} lines, {got}")

steps = ["existing duty", "entry into force", *(f"year {n}" for n in range(1, 11))]
bands = {"CIF<5": [150] * 12, "5<=CIF<15": [150, *range(100, 49, -5)], "CIF>= 15": [150, *range(75, 24, -5)]}
if [(r["cif_value_usd_750ml"], r["step"], r["duty"]) for r in load("wine-appendix")] != \
        [(b, s, f"{d}%") for b, ds in bands.items() for s, d in zip(steps, ds)]:
    fails.append("wine appendix differs from the printed table")

for line in open(ROOT / "data/source-files.sha256"):
    digest, name = line.split()
    p = ROOT / name
    if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
        fails.append(f"source file {name} missing or changed since build")
for f in fails[:40]:
    print("FAIL", f)
print(f"{len(fails)} failure(s); India {len(india)} lines, Australia {len(australia)} lines")
sys.exit(1 if fails else 0)
