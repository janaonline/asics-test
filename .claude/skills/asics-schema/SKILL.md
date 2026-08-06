---
name: asics-schema
description: Use whenever producing, editing, or reviewing ASICS 2027 triage rows for any vertical (UPD, Mobility, BMTC, or future tabs). Defines the exact 12-column output contract, the A1/A2/R/P/M class taxonomy, controlled vocabularies, source hierarchy, blocked sources, and confidence rules. Any agent emitting triage rows must load this first.
---

# ASICS 2027 triage row contract

Derived from the live workbook `ASICS_2027_triage.xlsx` (tabs: Summary, UPD (Tab2),
Mobility (Tab3), BMTC (Tab4)). Column order and header text below are **verbatim** from
that file. Do not rename, reorder, add, or drop columns.

## Output format

Emit **CSV only**. No prose, no markdown, no commentary before or after.
One file per vertical per city. UTF-8. Header row exactly:

```
Q_ID,Question,Section,Class,Temporality,Unit,Suggested authoritative source,First-cut answer,Source / citation,Confidence,Status,Notes
```

You do **not** write the .xlsx. `scripts/build_xlsx.py` does that. Your job ends at CSV.

## Column rules

| # | Column | Rule |
|---|---|---|
| 1 | `Q_ID` | Copy from the input question set verbatim. Never renumber. Sub-parts keep their suffix (`2a`, `2b`). Mobility IDs look like `A1`, `A2` — **these are question IDs, not class codes.** Never let a Mobility Q_ID leak into the Class column. |
| 2 | `Question` | Verbatim from the input set. Never paraphrase or shorten. |
| 3 | `Section` | Short thematic tag (`SDP framework`, `CMP`, `Governance`, `Composition`). Reuse the section tag already present for that Q_ID; invent one only for new questions. |
| 4 | `Class` | One of `A1` `A2` `R` `P` `M`. See taxonomy below. |
| 5 | `Temporality` | `Static` (law/policy text, stable across years) or `Dynamic` (changes annually or by administration). Nothing else. |
| 6 | `Unit` | `State`, `City`, `Parastatal`, or `City/State`. Nothing else. |
| 7 | `Suggested authoritative source` | Name the *document class*, not a URL (`State T&CP Act`, `DULT CMP PDF`, `GO / Govt notification`, `Parent Act`). Fill this even when the answer is Pending. |
| 8 | `First-cut answer` | Either a real answer, or exactly `Pending fetch`. Answers start `YES — `, `NO — `, or a bare value, then a one-line justification. Never write "Likely", "Probably", "Appears to". |
| 9 | `Source / citation` | Official-domain URL(s), semicolon-separated. Blank if and only if column 8 is `Pending fetch`. See source rules. |
| 10 | `Confidence` | `High`, `Med`, or `Low`. Blank if and only if column 8 is `Pending fetch`. Use `Med` — never the word `Medium`. |
| 11 | `Status` | `Researched` (has answer + citation) or `Source-identified` (Pending fetch). These must agree with columns 8–10; a mismatch is a hard error. |
| 12 | `Notes` | Caveats, reframing flags, why a row is stuck. Free text. Put honesty here rather than inflating column 8. |

## Class taxonomy

| Class | Meaning | Human action needed |
|---|---|---|
| `A1` | Primary public source reachable — statute, gazette, GO, official portal | Spot-check only |
| `A2` | Only secondary sources found | **Human must confirm primary source before scoring** |
| `R` | Held by a public authority, not proactively published — RTI required | File RTI |
| `P` | Paywalled but authoritative and traceable (IRC/BIS codes, legal databases) | Procure |
| `M` | Field audit, site visit, interview, expert judgement | Manual collection |

Classify by the **most stringent sub-question**. A row that is A1 on its mandate but R on its
compliance data is `R`.

## Source hierarchy — apply in order, stop at the first hit

1. Gazette notification / Government Order
2. Official government portal (`.gov.in`, `.nic.in`, state or city ULB / parastatal domain)
3. PRS Legislative Research — authoritative **secondary** only, forces `Class = A2`

Nothing else qualifies for column 9.

### Hard-blocked — never cite, in any column

`wikipedia.org` · `gstguntur.com` · `recruitmentresult.com` · any news site · any blog ·
any aggregator · any SEO content farm.

A blocked source is not "better than nothing". If only a blocked source exists, the row is
`Pending fetch` / `Source-identified` / blank confidence, with the reason in `Notes`.

> Known live defect this rule exists to prevent: BMTC rows 1 and 2 currently cite
> `en.wikipedia.org/BMTC` for a legal-basis question. Both must be re-researched against the
> RTC Act 1950 / Karnataka gazette, or reverted to Pending.

### Never fabricate

URLs, "Last Accessed" dates, citation titles, source names, GO numbers. Omit or flag as
unverified. A fabricated citation is worse than an empty cell, because it passes review.

### Never reclassify a source's type

A news announcement is not a GO. A press release is not a gazette notification.

## Confidence tiers

| Tier | Test |
|---|---|
| `High` | Primary official document read directly; the answer is stated in it, not inferred |
| `Med` | Official source found but indirect, undated, or the answer required inference |
| `Low` | Only weak corroboration; treat as a candidate answer requiring human verification |

Confidence describes **your evidence**, not your feeling. An A2 row can never be `High`.

## City handling — mandatory

The workbook has no city column. Therefore **one workbook per city**, and the city must be
named in the output filename and passed to the builder.

- Bengaluru and Lucknow are both first-class. Lucknow is a known recurring gap.
- Never carry a Bengaluru answer into a Lucknow row. Karnataka's documentation is unusually
  good; UP sources are thinner, often Hindi, often scanned. A thin Lucknow result is a real
  result — write `Pending fetch` and say why in `Notes`. Do not paper over it.
- `Static` / `Unit = State` rows still differ between Karnataka and Uttar Pradesh. Re-research
  them; do not assume reuse.

## Self-check before emitting

1. Header row matches byte-for-byte?
2. Every `Class` in {A1,A2,R,P,M}? No Mobility Q_ID leaked in?
3. Every `Researched` row has both a citation and a confidence?
4. Every `Pending fetch` row has blank citation and blank confidence?
5. Zero blocked domains in column 9?
6. `Med` spelled `Med`?
7. Row count equals the input question count — nothing silently dropped?
