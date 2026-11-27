---
name: abhyas-weekly-update
description: Run the weekly Abhyas status refresh on the stakeholder dashboard (index.html in this repo) — refresh class KPIs from the Abhyas app exports (scripts/build_class_data.py), meeting minutes, sales pipeline movement, new receiver/streamer schools and teachers (lookup files), Abhyas product roadmap (pulled from ~/bottle/bottle-roadmap/index.html), and teacher monthly payments. Use this whenever the user asks to "do the weekly update," "update the roadmap/dashboard for this week," "log this week's classes," "update teacher payments," "update meeting minutes," or gives any recurring Thursday-standup-style status to log.
---

# Abhyas Weekly Update

The dashboard is a static site in this repo:

- `index.html`: the stakeholder dashboard. Sections are `<div class="page" id="page-...">` blocks: `page-home`, `page-incentive-payment`, `page-sales`, `page-meetings`, `page-reach`, `page-product`, `page-archive`.
- `class-data.js`: generated class KPIs that the Home section renders. **Never edit by hand.** It is rebuilt by `scripts/build_class_data.py` from the files in `data/` (see `data/README.md`).
- `index-old.html`: the previous dashboard, **frozen**. Never edit it. The Archive section links into it.

**Edits to `index.html` only touch HTML inside the page containers. Never touch the `<script>` blocks** (routing and Home rendering live there). The file reuses the same class names many times, so always edit with a precise `Edit` call anchored on unique surrounding text (a label, a name, a date), never a regex sweep. A lazy regex silently corrupts a neighbouring row.

## Step 0 — Establish the date

Confirm today's Gregorian date and, if the user knows it, the Bikram Sambat (BS) equivalent. Existing entries are dated like `Aug 20, 2026 — Bhadra 4, 2083`. **Never invent or calculate the BS date yourself.** Ask the user, or leave only the Gregorian date. Getting this wrong is worse than leaving it blank.

## Step 1 — Gather inputs one question at a time

Ask **one item at a time, in order**: send a single item, wait for the reply, then move on. Do not bundle them into a checklist. Accept "no update" for any item, and never fabricate movement, a class or a number to fill a gap.

1. **App exports**: have the latest `sessions.csv`, `classes.csv` (and optionally `attendance.csv`, `users.csv`, `schools.csv`) been downloaded from the Abhyas app? Where are they? (They go into `data/private/`, which is gitignored.) Also ask for the current **admin panel totals** (a screenshot is fine) to update `data/platform-totals.json`, including its `as_of` date.
2. **Manual class count**: did the team log a class count by hand for this week (for the manual vs app comparison)? Get the period and the number.
3. **Meeting minutes**: this week's Thursday-meeting date and the list of discussion and decision points (each gets its own numbered line with an emoji, matching the existing style). Include any new implementation issues or blockers here: the old Issues page is archived.
4. **Sales**: any update this week (new prospect, meeting, stage change, contract signed, letter sent)? If nothing moved, say so.
5. **New schools, municipalities or teachers**: name exactly as in the app, municipality, role (streamer / receiver / local), status, the date the school's Abhyas account was created (a school counts as onboarded once it has an app account: set `account_in_app` to yes), and for a teacher their display name. A newly signed municipality also needs its `map_id` (`District|Name`) in `municipalities.csv` so it shows on the reach map. When a municipality is signed or moves stage, update its row in `data/emis-municipalities.csv` (add it with its EMIS municipality ID if new), and add new reached schools to `data/emis-schools.csv`; then run `python3 scripts/fetch_emis.py` (monthly is enough, EMIS changes slowly) and commit `emis-data.js`.
6. **Marketing**: archived on Nov 27, 2026. Do not ask; skip.
7. **Teacher monthly payment**: eligible/payable classes this month per teacher (classes that pass the Payable Class Criteria, not raw conducted classes), and which month this covers if it is not the one already shown.
8. **Product roadmap refresh**: ask whether to pull the latest Abhyas data from `~/bottle/bottle-roadmap/index.html` this run (Step 6). Ask **every run**. A "yes" only authorizes pulling and diffing; Step 6 still needs its own go-ahead before anything is written.

Do not start editing until all eight items have a real answer or an explicit "no update" / "skip".

## Step 2 — Refresh the class data

1. Copy the exports into `data/private/` as `sessions.csv`, `classes.csv`, `attendance.csv` (exact names).
2. Add any new teacher to `data/private/teachers.csv`, any new school to `data/schools.csv`, any new signed municipality to `data/municipalities.csv` (from Step 1.5). The school name must match the app export exactly.
3. If Step 1.2 gave a manual count, append a row to `data/manual-weekly.csv`.
4. Run `python3 scripts/build_class_data.py`. If it fails, report the error and stop: the script leaves `class-data.js` unchanged on failure.
5. Report what it printed: total classes held (and how many had no student log-ins), the reconciliation table, and any `WARNING: School not in data/schools.csv` lines (fix those in `schools.csv` and re-run).
6. If the rules file or script changed, run `python3 scripts/test_build_class_data.py`.

Do not type class numbers into `index.html`. Home reads everything from `class-data.js`.

## Step 3 — `page-meetings`

Insert a new dated block right after the `info-box info-blue` "Standing cadence…" line, **before** the most recent existing `<!-- ─── MEETING: … ─── -->` block (newest first). Copy the existing pattern exactly: a `section-head` with the date and BS date, a `visit-report-card`, and one `insight-row` per point with an emoji and a bold lead phrase. Never edit older entries.

## Step 4 — `page-sales`

- **Pipeline board** (`.board` → `.col` → `.card`): when an entity changes stage, move its `card` to the right column, update its `meta` and `next` lines, and update both columns' counts in their `<h4><span>N</span>`. A new entity gets a new card in the right column. Each entity appears exactly once.
- **Activity log**: prepend one row to the "Sales activity log" table, newest first.
- **KPI cards** at the top (FY signed, Q1 signed, live deployments, active pipeline, letters out): change only when a number actually changed. A signed municipality also goes into `data/municipalities.csv` (Step 2), which drives the Home municipality KPI.
- Update the "status as of" date in the `freshness` line.
- Leave the page untouched if there is no sales update.

## Step 5 — Marketing (archived)

Skip. Marketing was archived on Nov 27, 2026 and lives only in `index-old.html`, which this skill never edits.

## Step 6 — Product roadmap from bottle-roadmap → `page-product`

Only if the user said yes to Step 1.8. Otherwise skip, and say so in the Step 8 summary.

Source: `~/bottle/bottle-roadmap/index.html`, a **sibling repo, read-only**. Never write to it.

1. In that file, find `const PRODUCTS = [...]` → the object with `id:'abhyas'`. Pull `health`, `healthNote`, `currentGoal`, `currentPhase`, `nextMilestone`, `nextMilestoneDate`, `owner`, `resources`, `risks[]`, `dependencies[]`. Also read the Abhyas rows in the Gantt data (`label:'Abhyas — Learning Platform'`) for release status.
2. Map to this page's plain-language shape: the one-line summary box, the **Done / Now / Next / Later** cards (what each release does, its status and owner), the Risks table and the Timeline table. Write for leadership: what it does and when, not epic or ticket IDs.
3. **Diff before writing.** Put together a short before→after summary, and call out anything that moved backward or contradicts the current page.
4. **Show the summary and get an explicit go-ahead before touching `page-product`.** This is a required stop, even for a routine update.
5. Once confirmed, apply the changes and update the "Status as of …" date.

## Step 7 — `page-incentive-payment` (teacher monthly payment)

- Confirm which month this covers (defaults to the period already shown).
- Use the **eligible/payable** count per teacher from Step 1.7, not raw conducted classes, and not the app counts on Home (payments still use the manual counts until the team decides otherwise).
- Rate logic (per the Teacher Incentive rules, archived at `index-old.html#incentive`; confirm with the user if it may have changed): NPR 500/class up to the first 3,000 programme-wide classes in the fiscal year, then NPR 250/class. A teacher below the 10-payable-classes/month threshold shows as pending/not yet eligible rather than owed a partial amount. If the tier is unclear, ask.
- Rebuild the 3 summary tiles and the per-school/per-teacher table with its TOTAL row, keeping the existing pattern (school header row, one row per teacher, TOTAL row). A new month gets a new tab button and `pay-month` block like the existing ones.
- Update the period label and the closing info-box.

## Step 8 — Before presenting

- Re-read every page you touched. Make sure every `<tr>`, `<td>` and `<div>` you added is balanced and nothing leaked into a `<script>` block.
- Open `index.html` in a browser (or headless Chrome) and check that Home renders numbers and the touched sections display.
- Check that no teacher email appears in `index.html` or `class-data.js` (`grep -c @ class-data.js` must be 0).
- Give the user a full summary of every change this run: class refresh (totals and the reconciliation table), and each section touched (`page-meetings`, `page-sales`, `page-product`, `page-incentive-payment`, lookup files). If the product refresh was declined or its diff not approved, say so explicitly. Get their explicit confirmation before doing anything else.

## Step 9 — Commit only after that confirmation

- Never commit as an automatic last step, and never off an earlier "yes" that was about content, not the commit.
- Only commit if the user explicitly asks **and** has confirmed the Step 8 summary.
- Stage only the files this run changed, by name: `index.html`, `class-data.js`, `data/reconciliation.csv`, and any changed `data/*.csv`. **Never** stage `data/private/` or `index-old.html`, and never use a blanket `git add`.
- Write a commit message naming what changed (e.g. "Nov 27: refresh class data (195 live), log Nov 26 meeting, Godawari signed").

## Reference

| Where | What |
|---|---|
| `page-home` | Rendered from `class-data.js`. Do not edit by hand |
| `page-incentive-payment` | Teacher monthly payment tabs |
| `page-sales` | KPI cards, pipeline board, activity log, targets and pricing |
| `page-meetings` | Weekly meeting minutes (newest first) |
| `page-reach` | Map and school table. Update only when a school's map data changes |
| `page-product` | Done / Now / Next / Later roadmap, risks, timeline |
| `page-archive` | Links into frozen `index-old.html` |
| `data/` | Lookups, config, manual counts; `data/private/` holds exports and teacher emails (gitignored) |
