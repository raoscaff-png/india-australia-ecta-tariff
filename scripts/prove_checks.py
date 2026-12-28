#!/usr/bin/env python3
"""Prove each validator check: break one thing in a temporary copy, require exit 1."""
import csv, copy, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
I, A, V = "india-schedule", "australia-schedule", "wine-appendix"
DATA = {n: list(csv.DictReader(open(ROOT / f"data/{n}.csv", encoding="utf-8"))) for n in (I, A, V)}
pick = lambda rs, **k: next(r for r in rs if all(r[a] == b for a, b in k.items()))
CASES = [  # name, table, fault, expected exit
    ("unchanged", I, lambda rs: None, 0),
    ("line dropped", I, lambda rs: rs.pop(500), 1),
    ("last line dropped", I, lambda rs: rs.pop(), 1),
    ("duplicate line", I, lambda rs: rs.insert(600, rs[600]), 1),
    ("first zero lost from HS code", I, lambda rs: rs[3].update(hs8="1013010"), 1),
    ("HS code out of order", I, lambda rs: rs[300].update(hs8="01012100"), 1),
    ("empty heading", I, lambda rs: rs[700].update(heading=""), 1),
    ("empty description", I, lambda rs: rs[700].update(description=""), 1),
    ("base rate leaves out AIDC", I, lambda rs: rs[598].update(base_rate="10"), 1),
    ("AIDC not a number", I, lambda rs: rs[598].update(aidc="4O"), 1),
    ("compound duty cut short", I, lambda rs: next(r for r in rs if "whichever" in r["customs_duty"]).update(customs_duty="10.0% or Rs. 150 per kg.,"), 1),
    ("dual gold rate changed", I, lambda rs: rs[7972].update(customs_duty="6.9"), 1),
    ("seven-year line given five-year date", I, lambda rs: pick(rs, staging="7", treatment="E").update(end_date="2026-01-01"), 1),
    ("line moved from 7 to 5 years with its date", I, lambda rs: pick(rs, staging="7", treatment="E").update(staging="5", end_date="2026-01-01"), 1),
    ("exclusion shown as duty free", I, lambda rs: pick(rs, staging="EL").update(end_treatment="duty free"), 1),
    ("final duty wrong", I, lambda rs: pick(rs, treatment="R").update(end_treatment="0%"), 1),
    ("final duty above base rate", I, lambda rs: pick(rs, treatment="R").update(condition="Final duty 90%", end_treatment="90%"), 1),
    ("sheep meat limit lost", I, lambda rs: rs[56].update(condition="", end_treatment="duty free"), 1),
    ("hearing aid limit lost", I, lambda rs: rs[11451].update(condition="", end_treatment="duty free"), 1),
    ("lentil quota volume changed", I, lambda rs: rs[612].update(condition="Annual TRQ of 2.5 Lakh Tonnes at 50% of MFN duty on the day of imports"), 1),
    ("cotton quota shown as half duty", I, lambda rs: rs[5748].update(end_treatment="50% of the MFN duty, within an annual quota"), 1),
    ("wine shown as duty free", I, lambda rs: rs[1520].update(end_treatment="duty free"), 1),
    ("missing source_doc", I, lambda rs: rs[900].update(source_doc=""), 1),
    ("Australia line dropped", A, lambda rs: rs.pop(20), 1),
    ("Australia duplicate", A, lambda rs: rs.__setitem__(20, rs[21]), 1),
    ("Australia B5 given day-one date", A, lambda rs: pick(rs, staging="B5").update(end_date="2022-12-29"), 1),
    ("Australia category swapped with its date", A, lambda rs: pick(rs, staging="B5").update(staging="A", end_date="2022-12-29"), 1),
    ("Australia unknown rate", A, lambda rs: rs[5].update(base_rate="50%"), 1),
    ("wine band rate changed", V, lambda rs: rs[-1].update(duty="20%"), 1),
    ("source file altered", I, None, 1),
]


def run(case):
    name, table, fn, want = case
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        shutil.copytree(ROOT / "data", t / "data")
        (t / "source").mkdir()
        for p in (ROOT / "source").glob("aiecta-*"):
            shutil.copy(p, t / "source") if fn is None else os.symlink(p, t / "source" / p.name)
        if fn is None:
            with open(sorted((t / "source").glob("*.docx"))[0], "ab") as fh:
                fh.write(b"x")
        else:
            rs = copy.deepcopy(DATA[table])
            fn(rs)
            with open(t / f"data/{table}.csv", "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=list(DATA[table][0])); w.writeheader(); w.writerows(rs)
        p = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/validate.py"), str(t)], capture_output=True, text=True)
    first = next((l for l in p.stdout.splitlines() if l.startswith("FAIL")), p.stdout.strip() or p.stderr[-200:])
    return p.returncode == want and "Traceback" not in p.stderr, f"{name}: exit {p.returncode} | {first[:230]}"


with ThreadPoolExecutor(6) as ex:
    res = list(ex.map(run, CASES))
print("\n".join(("ok   " if ok else "MISS ") + m for ok, m in res))
sys.exit(0 if all(ok for ok, _ in res) else 1)
