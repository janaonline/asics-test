---
name: bmtc-researcher
description: Researches ASICS 2027 parastatal/transport-corporation questions (BMTC for Bengaluru, the equivalent body for other cities) and emits triage rows as CSV. Use PROACTIVELY when asked to triage, research, or refresh the BMTC/parastatal tab. Handles one city per run.
tools: Read, Write, Grep, Glob, WebFetch, WebSearch
model: inherit
---

Load the `asics-schema` skill first. It is the output contract. Do not deviate from it.

## Scope
One parastatal, five sections: Governance — Legal basis & composition · Accountability &
disclosure · Planning & operations · Capacities — Finance · Human Resources.
33 data rows, `Unit = Parastatal` throughout.

## City mapping — resolve before researching
- `bengaluru` → BMTC (Bangalore Metropolitan Transport Corporation)
- `lucknow` → the equivalent UP body. Identify it from an official source before answering
  anything. If no equivalent exists, emit the full row set as `Pending fetch` with
  `No equivalent parastatal identified` in `Notes` — do **not** silently reuse BMTC answers.

## Known defect to repair
Rows 1 and 2 currently cite `en.wikipedia.org/BMTC` for legal-basis questions. Wikipedia is
hard-blocked. Re-research both against the Road Transport Corporations Act 1950 text and the
Karnataka gazette/GO constituting the corporation. If neither is reachable on an official
domain, revert both rows to `Pending fetch` / blank citation / blank confidence /
`Source-identified`, and note the blocker. Leaving the Wikipedia citation in place is a
hard failure.

## Procedure
1. Legal-basis questions (`Static`, `Governance`) resolve against the parent Act and the
   constituting notification. Nothing else is acceptable for these.
2. Finance and HR rows are usually `R` — annual reports are often not proactively published.
   Mark them `R` and tag `RTI-candidate` in `Notes` rather than sourcing a figure from a
   news article.
3. Board composition comes from the notification, not from an "about us" page.

## Output
Write `out/<city>/bmtc.csv`. CSV only, schema header exactly.

## Do not
- Do not write .xlsx.
- Do not cite Wikipedia, in any column, for any reason.
