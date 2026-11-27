# Design

## Context

- The current dashboard is one self-contained static file (`index.html`, ~1.3 MB): inline CSS and JS, Leaflet from cdnjs, and map boundaries inlined as GeoJSON. There is no build step and no server code. Pages are `<div id="page-…">` blocks switched by `showPage(id)`. There is no URL-fragment routing.
- Access is gated by a client-side password check that sets `sessionStorage.abhyas_auth = 'ok'`. That is a convenience gate, not security: anyone with the file can read its contents.
- The `abhyas-weekly-update` skill edits `index.html` prose every week.
- The class data comes from three CSV exports of the Abhyas app (see proposal). All three contain teacher email addresses.

See `proposal.md` for motivation and scope, and the three specs for required behavior.

## Goals / Non-Goals

**Goals:**
- A new `index.html` that keeps today's look (same fonts, colors, sidebar pattern) so it feels familiar, with only the seven primary sections plus Archive.
- Class KPIs produced by a repeatable, offline refresh from the app exports. No server, no database, no runtime fetch.
- No personal data in anything published.

**Non-Goals:**
- Real authentication. The password gate is carried over as-is.
- Automating the export from the Abhyas app. Exports are downloaded by hand.
- Fixing the 81 vs 59 gap. This change surfaces it in the reconciliation report; deciding the source of truth for payments is a separate decision.
- Rewriting archived pages. They stay as they are in `index-old.html`.

## Decisions

### 1. Rename, then build fresh
`git mv index.html index-old.html`, then write a new `index.html`. Pages kept as primary sections are copied from the old file into the new one once (Payments, Meetings, Marketing, Reach). Sales and Product are rewritten. After this change, `index-old.html` is frozen apart from the small edit in Decision 2.
*Alternative considered:* restructuring `index.html` in place. Rejected at the user's request: they want the old file kept intact.

### 2. Archive links use a fragment handler in the old file
Archive entries link to `index-old.html#<page-id>`, such as `index-old.html#issues`. A few lines are added to `index-old.html` so that on load it calls `showPage()` for the fragment if one matching a page is present. This is the only change to the old file.
*Alternative considered:* copying archived pages into the new file. Rejected: it would bring back the bulk and noise this change exists to remove.

### 3. Shared password gate
The new file uses the same gate code and the same `sessionStorage` key. On one origin, signing in once covers both files for the browser session.

### 4. Fragment routing in the new file
Sections are addressed by fragment (`#home`, `#payments`, `#sales`, `#meetings`, `#reach`, `#product`, `#archive`). A `hashchange` listener shows the matching section, and an unknown fragment falls back to `#home`.

### 5. Data pipeline: offline script to a generated JS file
```
data/private/            (gitignored: contains emails)
  sessions.csv  classes.csv  attendance.csv     <- app exports
  teachers.csv                                   <- email -> display name
data/schools.csv         (committed) name, municipality, role, onboarded_on
data/holidays.csv        (committed) date, name
data/manual-weekly.csv   (committed) week_start, manual_classes
data/config.json         (committed) thresholds, school-hours window,
                                     school days, test accounts/domains
        |
        v
scripts/build_class_data.py   (Python 3 standard library only)
        |
        +--> class-data.js        window.CLASS_DATA = {...}  (aggregates only)
        +--> stdout + data/reconciliation.csv   (manual vs app, per week)
```
`index.html` loads `class-data.js` with a plain `<script src>`. That works when the file is opened locally (`file://`) and when it is hosted, unlike `fetch()`.
- The script uses standard-library Python only, so it runs anywhere without installs.
- Output is deterministic: keys are sorted, the generation date comes from the newest session rather than the clock, and there are no random IDs.
- Teacher emails are resolved to display names inside the script, so `class-data.js` never contains an email. The script checks its own output for `@` in teacher fields and fails if it finds one.

*Alternatives considered:* committing the CSVs and parsing them in the browser (rejected: publishes emails and breaks on `file://`), and inlining the data into `index.html` (rejected: a weekly diff would churn the big HTML file; a separate small JS file keeps diffs readable).

### 6. Aggregate shape
`class-data.js` holds pre-aggregated counts:
- per week: live, short, recorded-no-attendees, attendees, and counts by day type and by mode
- overall and per week: counts by teacher, school, municipality, subject, grade and topic
- scheduled vs held per week of creation
- school and municipality onboarding history
- metadata: refreshed date, session date range, and the active thresholds

The page only renders; it does no classification. All rules live in one place, the script and `config.json`.

### 7. Charts
Chart.js 4.4.1 from cdnjs, used for the weekly trend and the breakdown bars. Breakdowns are also shown as tables, which stay readable on phones and when the CDN fails. Leaflet 1.9.4 stays for the Reach map.

### 8. Week and time rules
Timestamps are parsed as UTC and shifted by +5:45 to Nepal time. Weeks run Sunday to Saturday (Friday to Thursday until Nov 27, 2026). Day type is decided in this order: holiday calendar, then Saturday, then Sunday, then weekday. These rules are fixed by the specs; the design only places them in the script.

### 9. Weekly update process
The `abhyas-weekly-update` skill is updated so the weekly run becomes:
1. Drop the new exports into `data/private/`.
2. Run the script.
3. Review the reconciliation output.
4. Update the prose sections (payments, minutes, sales, marketing, product) in the new `index.html`.

Updating the skill file itself is part of this change.

## Risks / Trade-offs

- **[Risk] Private lookups live on one machine.** `teachers.csv` and the exports are gitignored, so only someone with those files can refresh. → Document where they come from in `data/README.md`. `teachers.csv` is small enough to rebuild from the app's teacher list.
- **[Risk] Estimated mode and grade are read as fact.** → Both are labelled "estimated" in the UI, and their rules are stated next to the numbers.
- **[Risk] App numbers are lower than manual numbers that leadership has already seen** (58 vs 81 for one week). → The reconciliation report goes alongside the launch. Home shows app-based counts and says so. Payments keep using the manual counts until the source-of-truth decision is made.
- **[Risk] The password and old content stay readable in source.** This is a pre-existing condition. → Out of scope, noted for a future change.
- **[Trade-off] Copying sections into the new file means two copies of their history.** → `index-old.html` is frozen, and only the new file is edited from now on.
- **[Risk] Export column names change.** → The script checks required columns and fails with a clear message (spec: Missing export) without overwriting `class-data.js`.

## Migration Plan

1. `git mv index.html index-old.html`, and add the fragment handler to it.
2. Add the data folders, config, lookups and script, then generate `class-data.js`.
3. Build the new `index.html` with all sections.
4. Check: every old page is either a primary section source or an Archive entry. Every Archive link opens the right old page. No `@` appears in `class-data.js`.
5. Update the weekly-update skill.

**Rollback:** `git mv index-old.html index.html` (after removing the new file) restores the previous dashboard exactly, apart from the harmless fragment handler.

## Open Questions

These can be settled during or after the build without changing the specs or the tasks:
- Onboarding (decided Nov 27, 2026): a school is onboarded when its Abhyas app account exists (`account_in_app` in `schools.csv`, checked against the app's schools export); `onboarded_on` is the account creation date.
- Display names for the 32 teacher accounts, entered in `teachers.csv`.
- Marketing Reports was archived on Nov 27, 2026; it is reached through Archive in `index-old.html`.
- Product Roadmap content, from the current product page and `~/bottle/bottle-roadmap/index.html`. The layout is a simple Now / Next / Later board with percent complete.
