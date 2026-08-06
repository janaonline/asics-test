---
description: Run ASICS 2027 triage for one vertical and one city, or build the workbook.
argument-hint: <upd|mobility|bmtc|all|build> <bengaluru|lucknow>
allowed-tools: Task, Bash, Read, Write
---

Arguments: `$ARGUMENTS` — first token is the vertical, second is the city.

## Routing

| Vertical | Agent to invoke |
|---|---|
| `upd` | `upd-researcher` |
| `mobility` | `mobility-researcher` |
| `bmtc` | `bmtc-researcher` |
| `all` | all three, one at a time, then build |
| `build` | skip research, go straight to step 3 |

## Steps

1. Confirm the city is `bengaluru` or `lucknow`. If neither, stop and ask — do not guess.
   If the city is `lucknow`, remind the operator that Lucknow is the known coverage gap and
   that no Bengaluru answer may be reused.

2. Invoke the matching subagent(s) explicitly, once per vertical, passing the city. Each
   writes `out/<city>/<vertical>.csv` and nothing else. Do not run them in parallel against
   the same output directory.

3. Validate, then build, then recalculate:

```bash
python3 scripts/validate.py out/<city>/upd.csv out/<city>/mobility.csv out/<city>/bmtc.csv

python3 scripts/build_xlsx.py --city <city> \
  --upd out/<city>/upd.csv \
  --mobility out/<city>/mobility.csv \
  --bmtc out/<city>/bmtc.csv \
  --out out/ASICS_2027_triage_<city>.xlsx

python3 /mnt/skills/public/xlsx/scripts/recalc.py out/ASICS_2027_triage_<city>.xlsx
```

4. If validation fails, report the violations verbatim and stop. Do not build a workbook from
   failing CSVs, and do not pass `--skip-validation`.

5. On success, report only: output path, row count per tab, and the Researched vs
   Source-identified split. Do not summarise the findings — the workbook is the deliverable
   and Ulka reads it directly.
