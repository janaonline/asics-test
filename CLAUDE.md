# CLAUDE.md

Guidance for Claude Code sessions working in this repository. For the full
human-facing setup/usage walkthrough, see [README.md](README.md) — this file only
covers what a session needs to operate correctly and avoid known traps.

## What this repo is

ASICS is a Claude Code-driven toolkit for Indian city data: an AQI (air quality)
pipeline, a MOSPI (government environmental statistics) pipeline, and an RTI
(Right to Information) `.docx` application generator. There is no traditional build:
no `package.json`, no `requirements.txt`, no tests, no linter, no CI. Everything is
implemented as `.claude/commands/*.md` slash commands backed by `.claude/skills/*.md`
skill instructions, which in turn drive Python/Node scripts in `.claude/scripts/`.

## The one rule that matters: execution model

**The Claude Code sandbox has no outbound network access.** Every script that hits a
network (`get_token_parse_aqi.py`, `fetch_mospi_data.py`, `refresh_sheets.py`,
`read_tabs.py`) will fail with 403/tunnel errors if run directly from the sandbox.
Real network access happens on the host Mac via **launchd**, relayed through trigger
files:

1. Claude touches a trigger file.
2. launchd's `WatchPaths` detects the change and runs a shell wrapper on the host.
3. The wrapper runs the Python script(s) and writes an exit code to a done file.
4. Claude polls the done file's mtime (must be newer than the trigger's) and then
   reads `run.log` for results.

| Pipeline | Trigger | Done marker | Poll interval / timeout | Shell wrapper | launchd plist |
|---|---|---|---|---|---|
| AQI (`/run-aqi`, `/refresh-sheets`) | `.claude/scripts/.run_trigger` | `.claude/scripts/.run_done` | 5s / 3 min | `run_aqi.sh` | `org.asics.aqi-fetch.plist` |
| MOSPI (`/run-mospi`) | `.claude/scripts/.mospi_trigger` | `.claude/scripts/.mospi_done` | 5s / 5 min | `run_mospi.sh` | `org.asics.mospi-fetch.plist` |

Both share `.claude/scripts/run.log` as the log file. `run_aqi.sh` also has a
side-path: if `.claude/scripts/.read_tabs_trigger` exists, it runs `read_tabs.py`
instead (a diagnostic that dumps existing Google Sheet tab contents to
`tab_structures.json`) rather than the normal AQI fetch.

The RTI generator (`/rti`) is different — it's local Node.js with no network call,
so it just runs directly (see below).

## Commands → skills → scripts map

| Command | Skill | Script(s) it runs |
|---|---|---|
| `/add-city <slug>` | `.claude/skills/aqi-SKILL.md` | none — validates and appends to `cities.md` directly |
| `/run-aqi [slug]` | `.claude/skills/aqi-SKILL.md` | `get_token_parse_aqi.py` → `refresh_sheets.py` (via `run_aqi.sh`) |
| `/refresh-sheets` | `.claude/skills/aqi-SKILL.md` | `refresh_sheets.py` only (via `run_aqi.sh`, same trigger as `/run-aqi`) |
| `/check-cities` | `.claude/skills/aqi-SKILL.md` | none — HTTP-checks each slug directly |
| `/run-mospi` | `.claude/skills/mospi-SKILL.md` | `fetch_mospi_data.py` (via `run_mospi.sh`) |
| `/rti <description>` | `.claude/skills/rti-SKILL.md` | `rti_generator_template.js` (copied, edited, run with Node) |

## Key facts to get right

- **Google Sheet.** The canonical AQI sheet, confirmed correct by the project owner,
  is: `https://docs.google.com/spreadsheets/d/12ACHhm1YvH9zZizVANrI9pARGWIa6TH-9FO7_ziavNs/edit?usp=sharing&ouid=102956209339329867119&rtpof=true&sd=true`.
  Note that `refresh_sheets.py` and `read_tabs.py` currently hardcode a *different*,
  stale `SHEET_ID` (`1ptt1Lye__zLQQB-3_wAASvMsaoJsXYAmWLsws078DtQ`) — a known code
  discrepancy to fix in a future change, not something to "correct" in documentation.
- **Service account key.** `refresh_sheets.py` expects it at `~/keys/sheets-key.json`
  (home-directory relative). `read_tabs.py` instead looks for
  `.claude/scripts/keys/sheets-key.json` (script-directory relative) — a pre-existing
  inconsistency between the two scripts, not something to paper over.
- **`cities.md` format.** One slug per line, `india/<state>/<city>` (e.g.
  `india/karnataka/mysuru`). Order is meaningful — it defines the 1-indexed `city_id`
  used across every Google Sheet tab. Always edit in place; never delete a slug, even
  a 404ing one (correct it instead).
- **RTI flow.** `.claude/scripts/rti_generator_template.js` is the reusable template
  (edit the variables block at the top: `authority`, `officeAddress`, `infoRequests`,
  applicant fields, output filename). For each request, copy it to a new script,
  fill in the variables, and run it with Node — `.claude/scripts/generate_rti.js` is
  a real worked example (a BBMP park RTI) showing this pattern in practice. Requires
  the `docx` npm package installed globally (`npm install -g docx`) and, per
  `rti-SKILL.md`, a specific `NODE_PATH` pointing at the project owner's nvm install.
  Output is a `.docx` file (gitignored, not committed).
- **Data output.** Both fetch scripts write to the repo-root `data/` directory only
  (`data/aqi/<state>/<city>.json`, `data/mospi/<indicator>.json`) — there is no
  script-local mirror under `.claude/scripts/data/`, despite some docs implying one.
  `data/` is gitignored; it's generated locally by the pipelines, not part of the repo.

## Repo quirks worth knowing

- **This checkout is on Windows; the pipeline assumes macOS.** `run_aqi.sh`,
  `run_mospi.sh`, both `.plist` files, and the skill docs all hardcode the absolute
  path `/Users/pradeep/Work/asics-test/...` and rely on macOS `launchd`/`launchctl`.
  This repo is currently checked out at `d:\projects\asics-test` on Windows — the
  launchd relay cannot be triggered or run as-is in this environment. Only the
  pure-stdlib Python fetchers and the Node RTI generator are OS-portable in
  isolation; don't expect `/run-aqi` or `/run-mospi` to complete here.
- **No build tooling exists.** No `package.json`, `requirements.txt`, tests, or
  linter anywhere in the tree — there is nothing to "run the build" or "run the
  tests" for. Python dependencies (`google-auth`, `google-api-python-client`) are
  installed ad hoc by `run_aqi.sh` at runtime; Node's `docx` package must be
  installed globally beforehand.
- **Minor pre-existing code oddities (informational — not being fixed here):**
  `get_token_parse_aqi.py`'s `main()` body is mis-indented, so the actual fetch logic
  runs at module top-level rather than inside `main()` (it still works when run as a
  script, just structurally misleading); `generate_rti.js`'s closing `console.log`
  names a different output file than the one it actually writes; `.mospi_trigger`/
  `.mospi_done` are tracked in git while their AQI counterparts (`.run_trigger`/
  `.run_done`) are gitignored.
