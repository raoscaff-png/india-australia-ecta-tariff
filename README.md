# India and Australia ECTA: tariff commitments, line by line

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25731650.svg)](https://doi.org/10.5281/zenodo.25731650)

Every tariff commitment in the Australia-India Economic Cooperation and Trade Agreement (in force 29 December 2022), read from the official schedules and put in tables.

- **India's schedule:** 11,908 tariff lines at HS 8 digits, with the duty, base rate, staging, conditions, what each line ends at and when.
- **Australia's schedule:** 6,480 tariff lines at HS 8 digits.
- **India's wine appendix:** the duty for each price band and step.

Compiled by Anil Yadav and RAOSCAFF from the agreement text published by Australia's Department of Foreign Affairs and Trade.

## What India committed to

| Outcome for originating Australian goods | Tariff lines |
|---|---|
| Duty free on entry into force, 29 December 2022 (154 of these already had a 0% base rate) | 4,752 |
| Duty free from 1 January 2024 | 196 |
| Duty free from 1 January 2026 | 811 |
| Duty free from 1 January 2028 | 2,483 |
| Duty free from 1 January 2031 | 6 |
| Duty free only for named goods: sheep meat (8 lines), hearing aids, cochlear implants, demonstration models | 11 |
| Cut to a printed final duty, from 2.5% to 50%: 47 lines by 2026, 42 by 2028 | 89 |
| Wine and vermouth: cut by price band | 13 |
| Annual quota: lentils, almonds, oranges, mandarins, pears, cotton | 7 |
| Excluded from any commitment | 3,540 |
| **Total** | **11,908** |

## What Australia committed to

| Category | Outcome for originating Indian goods | Tariff lines |
|---|---|---|
| A | Duty free on entry into force (3,209 of these already had a 0% base rate) | 6,367 |
| B5 | Duty free from 1 January 2026 | 113 |

## Files

| File | What it holds |
|---|---|
| `data/india-schedule.csv` | India's commitments, one row per tariff line |
| `data/australia-schedule.csv` | Australia's commitments, one row per tariff line |
| `data/wine-appendix.csv` | India's wine duty by price band and step |
| `data-dictionary.md` | Every column, its meaning and allowed values |
| `sources.csv` | The official files, their URLs, licence and checksums |
| `scripts/build.py` | Rebuilds the CSVs from `source/` |
| `scripts/validate.py` | Fails on any row that breaks the contract |
| `scripts/crosscheck.py` | Compares every printed cell with a second reading (macOS, uses `textutil`) |
| `scripts/crosscheck_pdf.py` | Compares India's schedule with DFAT's PDF edition (needs `pdftotext`) |
| `scripts/prove_checks.py` | Breaks the data on purpose and requires the validator to fail |
| `MUTATION-LOG.txt` | The output of that proof |

The scripts need only Python 3. DFAT's site does not serve scripted downloads, so the source files are kept in `source/`.

## How it is checked

- **Two independent readings.** The build reads the Word files' own XML. `crosscheck.py` converts them with a different tool and compares every printed cell of all 18,388 lines, ignoring spacing.
- **The PDF edition.** `crosscheck_pdf.py` also compares India's schedule with the separate PDF that DFAT publishes. All eight printed columns match in order over its 885 pages. The two editions differ in two small ways: the PDF cuts the long duty text on 145 vehicle lines at the foot of the page, and seven descriptions (four lines, three headings) differ by one hyphen. The Word text is used.
- **A validator** checks line counts, code format and order, that the base rate is the customs duty plus AIDC, that each staging category carries its date, and that quotas, named goods and wine carry their conditions.
- **The validator is proven** by 29 deliberate faults, each of which it must catch (`MUTATION-LOG.txt`).

## Limits

- This is the agreement's schedule, not India's or Australia's current applied tariff. Check the applied rate before a shipment.
- Goods must meet the agreement's rules of origin to get these rates.
- Year one ran from 29 to 31 December 2022, so three, five, seven and ten instalments finish on 1 January 2024, 2026, 2028 and 2031. DFAT's guide [Using ECTA to do business with India](https://www.dfat.gov.au/trade/agreements/in-force/australia-india-ecta/using-ecta-do-business-india) gives the same dates.
- Yearly rates between the start and the end date are not tabulated.
- The wine appendix is titled for HS 2204, but the schedule also applies it to two HS 2205 lines (vermouth). No end date is given for these 13 lines, because the duty depends on the price band.
- Lines 712 and 1912 print a final duty equal to their base rate (15% and 2.5%). They are kept as printed.
- Gold and silver lines print two rates ("6.9/7.5"), line 10464 prints "10 or 15", and vehicle lines describe their duty in words. Their `base_rate` is left empty.
- Text is as printed, including the source's spelling and abbreviations.

## How to cite

Yadav, Anil and RAOSCAFF (2026). *India and Australia ECTA: tariff commitments, line by line*, version 1.0. RAOSCAFF. https://doi.org/10.5281/zenodo.25731650

## Licence

The compilation is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reuse it freely with credit to Anil Yadav and RAOSCAFF. A link to https://raoscaff.com/trade/routes/australia-to-india is appreciated.

Source material: Department of Foreign Affairs and Trade website - www.dfat.gov.au, licensed under CC BY 4.0. It has been turned into tables, with headings, base rates, outcomes and dates added.

See also: [Australia to India trade](https://raoscaff.com/trade/routes/australia-to-india?src=gh-data-india-australia-ecta-tariff) · [India and New Zealand FTA tariff dataset](https://github.com/raoscaff-png/india-nz-fta-tariff) · [India and UK CETA tariff dataset](https://github.com/raoscaff-png/india-uk-ceta-tariff) · [New Zealand and UAE CEPA tariff dataset](https://github.com/raoscaff-png/nz-uae-cepa-tariff) · [RAOSCAFF](https://raoscaff.com?src=gh-data-india-australia-ecta-tariff)
