# Data dictionary

Read HS codes as text: many start with 0.

## data/india-schedule.csv

| Column | Meaning |
|---|---|
| `s_no` | Line number printed in the schedule, 1 to 11908 |
| `hs8` | HS code at 8 digits. The source drops the first zero (`1012100`); it is restored here (`01012100`) |
| `heading` | The schedule's text for the 4-digit heading the line sits under. Use it to read lines described only as "Other" |
| `description` | Description as printed |
| `customs_duty` | "Customs Effective Rates" as printed: a percentage without its sign, or a duty in words |
| `aidc` | Agriculture Infrastructure and Development Cess, %. Empty where the schedule prints none |
| `base_rate` | Base rate, %: customs duty plus AIDC (Section 2A, note 2). Empty where the duty is not a single percentage |
| `staging` | As printed: `EIF`, `3`, `5`, `7` or `10` annual instalments, `TRQ`, or `EL` |
| `treatment` | As printed: `E` elimination, `R` reduction, `T` quota, `C` other condition, `EL` exclusion list |
| `condition` | Condition as printed. 1 lakh is 100,000 |
| `end_treatment` | What the line ends at |
| `end_date` | When it reaches that, ISO date. Empty for quotas, exclusions and wine |
| `source_doc` | Source file name |

## data/australia-schedule.csv

| Column | Meaning |
|---|---|
| `hs8` | HS 2017 code at 8 digits, with dots as printed |
| `heading` | The schedule's text for the 4-digit heading |
| `description` | Description as printed. Leading dashes show its level |
| `base_rate` | Base rate as printed. TSS is total soluble solids |
| `staging` | `A` or `B5`, defined in Section 2A, Part 2A-1, note 6 |
| `end_treatment`, `end_date`, `source_doc` | As above |

## data/wine-appendix.csv

India's duty on Australian wine by import value. One row per price band and step.

| Column | Meaning |
|---|---|
| `cif_value_usd_750ml` | CIF value in US dollars of a 750 ml bottle, as printed |
| `step` | Column heading in the appendix, in lower case |
| `duty` | Duty at that step |
