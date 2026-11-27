# Tasks

## 1. Preserve the old dashboard

- [x] 1.1 Rename `index.html` to `index-old.html` with `git mv`, and verify `git status` shows a rename, not a delete plus an add
- [x] 1.2 Add a fragment handler to `index-old.html` that calls `showPage()` for a fragment matching a page id, and verify `index-old.html#issues` opens the Implementation Issues Log and `index-old.html` alone still opens Overview

## 2. Data inputs and config

- [x] 2.1 Create `data/private/` and add it to `.gitignore`, then verify a file placed there is not listed by `git status`
- [x] 2.2 Copy the three exports (`sessions.csv`, `classes (1).csv` as `classes.csv`, `attendance.csv`) into `data/private/`, and verify the row counts are 396, 521 and 390
- [x] 2.3 Create `data/private/teachers.csv` (email, display_name) for every teacher email in the exports, with names taken from the payment tables where known, and verify every export email has a row
- [x] 2.4 Create `data/schools.csv` (name, municipality, role, onboarded_on) for every school in the exports and the dashboard, and verify every non-blank export school name matches a row exactly
- [x] 2.5 Create `data/holidays.csv` with FY 2083–84 public holidays (Dashain, Tihar and others), and verify the Dashain dates from Oct 2026 are present
- [x] 2.6 Create `data/manual-weekly.csv` from the weekly counts logged in `index-old.html` and git history, and verify Oct 30 – Nov 5, 2026 shows 81
- [x] 2.7 Create `data/config.json` with the class thresholds (originally 20 and 5 minutes; revised Nov 27 to 5 minutes, no minimum log-ins), the school-hours window (10:00–16:00), school days (Sunday–Friday) and test accounts (`yopmail.com`), and verify it parses as JSON
- [x] 2.8 Write `data/README.md` covering where each file comes from, which files are private, and the refresh command, and verify a reader can follow it to run a refresh

## 3. Refresh script

- [x] 3.1 Write `scripts/build_class_data.py` (standard library only) that loads and validates the inputs, failing without writing output when a file or required column is missing. Verify by removing `sessions.csv` and confirming the error names it and `class-data.js` is unchanged
- [x] 3.2 Implement Nepal-time conversion, the Friday–Thursday week, and day type (holiday, then Saturday, then Sunday, then weekday), and verify a 19:00 UTC Thursday session lands on the next Friday and a Dashain weekday is a holiday class
- [x] 3.3 Implement session classification (live, short, recorded no attendees, excluded under 5 minutes, test account) using the config, and verify the week of Oct 30 – Nov 5, 2026 gives 58 live classes (59 classes held after the Nov 27 rule revision)
- [x] 3.4 Implement inferred class mode and the recorded-mode override, and verify an 11:15 Monday session is "smartboard in class" and an 18:30 Wednesday session is "from home"
- [x] 3.5 Implement session-to-class linking (class ID first, then a unique teacher/school/subject/date match) and grade parsing from class names, and verify "Class 9, Computer" gives 9, "SEE …" gives 10, "Indices" gives unknown, and ambiguous matches stay unlinked
- [x] 3.6 Implement the aggregates from design Decision 6 and write `class-data.js` deterministically, and verify two runs produce byte-identical files
- [x] 3.7 Add the privacy check that fails the run if any email appears in the output, and verify `grep -c @ class-data.js` returns 0
- [x] 3.8 Write the reconciliation output (stdout and `data/reconciliation.csv`) of manual vs app counts per week, and verify the Oct 30 – Nov 5 row reads 81, 58, 23

## 4. New dashboard shell

- [x] 4.1 Create the new `index.html` with the old file's fonts, colors and sidebar style, the same password gate and `sessionStorage` key, and a nav with the seven sections plus Archive. Verify the password prompt appears and, once signed in, opening `index-old.html` does not prompt again
- [x] 4.2 Add fragment routing with a Home fallback, and verify `#sales` opens Sales, an unknown fragment opens Home, and the browser back button moves between sections
- [x] 4.3 Load `class-data.js` and show the freshness label on Home, and verify the refresh date and session range match the script output
- [x] 4.4 Make the layout phone-friendly, and verify at 375 px wide that no section scrolls horizontally and wide tables scroll inside their containers

## 5. Home and class KPIs

- [x] 5.1 Build the headline scorecard (total classes held, this week, schools onboarded, municipalities, teachers who have taught (renamed from "active teachers" Nov 27)) with weekly change and targets, and verify the values match `class-data.js`
- [x] 5.2 Build the week-by-week trend for classes held and cumulative schools and municipalities, including zero weeks, and verify the Dashain weeks appear with low or zero counts rather than gaps
- [x] 5.3 Build the breakdowns (teacher, school, municipality, subject, grade, topic) with a week picker, as charts with tables, and verify each breakdown's total equals the classes held total for the chosen period
- [x] 5.4 Build the day-type, class-mode (labelled estimated), scheduled vs held, and excluded-session KPIs, and verify the "estimated" label and its rule text are visible
- [x] 5.5 Build the streamer/receiver block, showing school counts and "not recorded yet" for per-receiver classes, and verify it shows the message while there is no receiver field
- [x] 5.6 Build the attendance KPIs (total attendances, average per class held, overall and weekly), and verify one week's average against a hand calculation from the script output
- [x] 5.7 Add the Platform totals row from `data/platform-totals.json` (admin panel figures with an as-of date) with a cross-check warning against users, schools and classes exports, and verify the 12 totals render on Home

## 6. Content sections

- [x] 6.1 Move Monthly Payment to Teachers (all month tabs) from `index-old.html`, and verify the Kartik 2083 total still reads NPR 58,500
- [x] 6.2 Build Sales as one pipeline view (prospect, meeting, MOU, signed, paid, live) merging sales, sales-old, salestracker, SchEMS and ERDCN, and verify every municipality or institute named in those five pages appears once
- [x] 6.3 Move Marketing Reports with the current YouTube content plus empty slots for events, social media and press, and verify the YouTube link works
- [x] 6.4 Move Weekly Meeting Minutes, and verify the newest and oldest meetings from the old page are both present
- [x] 6.5 Move Abhyas Reach (map and inlined boundaries), and verify the map renders with province and district boundaries at desktop and phone widths
- [x] 6.6 Build Product Roadmap as a Now / Next / Later board with percent complete, from the old product page and `~/bottle/bottle-roadmap/index.html`, and verify the smartboard app item shows its latest progress

## 7. Archive

- [x] 7.1 Build the Archive section listing every non-primary old page, each linking to `index-old.html#<page-id>`, and verify every link opens the correct page
- [x] 7.2 Check coverage: compare the old file's page ids with the primary sources plus the Archive list, and verify none are missing

## 8. Process and integration

- [x] 8.1 Update `.claude/skills/abhyas-weekly-update/SKILL.md` for the new weekly flow (exports, then script, then reconciliation, then prose sections in the new `index.html`), and verify the skill no longer tells anyone to edit `index-old.html`
- [x] 8.2 Run the full refresh end to end from fresh exports and open both files in a browser, and verify there are no console errors, all sections render, and `grep -c @ index.html class-data.js` finds no teacher emails

## Workflow follow-up

- Share the reconciliation report with leadership alongside the launch.
- Decide the source of truth for teacher payments (proposal Open Questions).
- Ask product for the v2 fields: `class_id` on sessions, grade at class creation, class mode, and receiver school(s).
- Archive this change once it is built and verified.
