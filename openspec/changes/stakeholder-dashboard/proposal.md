# Proposal

## Why

The current Abhyas dashboard (`index.html`, 33 pages, ~1.3 MB) is an internal operations log: teacher-level prose, irregular weekly deltas, and many parked or historical pages side by side. Leadership and the internal team cannot quickly see whether Abhyas is on track, and the class numbers come only from hand-typed weekly counts. Now that the Abhyas app exports every session (`sessions.csv`), created classes (`classes.csv`) and attendance (`attendance.csv`), the class KPIs can be computed from the source instead of typed in.

## What Changes

- Build a **new `index.html`** as the stakeholder dashboard. The current dashboard is kept unchanged in content as **`index-old.html`**, and the new Archive section links into it.
- Organize the new dashboard around six primary sections (seven at first; Marketing was archived on Nov 27, 2026) for leadership and the internal team:
  - **Home – weekly scorecard**: schools onboarded, municipalities, and classes run, shown week by week against targets.
  - **Monthly Payment to Teachers** (from the current incentive-payment page).
  - **Sales**: one view of all sales activities and pipeline status, merging the current sales, sales-old, salestracker, SchEMS and ERDCN pages.
  - ~~**Marketing reports**~~ (archived Nov 27, 2026).
  - **Weekly meeting minutes**.
  - **Abhyas reach map** (promote the existing reach page).
  - **Product roadmap**, rebuilt so current product development is easy to grasp.
- Every other page (impl, issues, journey, grants, scale, policy, milestones, decisions, training, ideas, data, visit reports, field visits, LMC report, Gauthali, the existing archive, and the superseded `-old` pages) is reached through an **Archive** section that opens it in `index-old.html`. Nothing is deleted.
- Add a **class-delivery KPI breakdown**: total classes, plus classes by week, teacher, school, municipality, subject, grade, and topic. Sunday, holiday and weekday classes are separate KPIs, as are smartboard-in-classroom vs from-home classes and streamer vs receiver schools. Classes scheduled vs held is also a KPI (in the current export, 128 of 511 created classes never ran).
- Compute class KPIs from three Abhyas app exports, joined with small maintained lookup files (school → municipality and onboarding date, teacher email → display name, holiday calendar):
  - `sessions.csv` (**primary source for class counts**): one row per session with a unique `session_id`, teacher, school, subject, start and end time, duration, attendee count and recording status. 396 sessions as of Nov 26, 2026.
  - `classes.csv`: each created class (name/topic, teacher, school, subject, sharing scope, enrolled count, session count, created date). Used for classes scheduled vs held and for topics. Its session counts total 396, matching `sessions.csv`.
  - `attendance.csv`: attendance per session (enrolled, attended, minutes, drop-offs, smartboard joins). Used for attendance KPIs only.
- **A class held** is a finished session of 5 minutes or more, matching what the app counts as finished. Sessions with no student log-ins still count (students watching a classroom smartboard do not log in) and are shown as a separate "no student log-ins" figure. (Revised Nov 27, 2026: the first rule, 20+ minutes with at least one attendee, counted 10 of the 20 classes held in the week of Nov 20–26.)
- Ship in two phases:
  - **v1**: KPIs the exports already support (total, weekly, teacher, school, subject, topic, Sunday, Saturday, scheduled vs held, attendance) plus those enabled by the lookups (municipality, schools onboarded, holidays). Two v1 values are inferred and labelled as such on the dashboard:
    - **class mode**: a session that starts during school hours on a school day counts as "smartboard in class"; any other session counts as "from home".
    - **grade**: read from class names where possible ("Class 12, Computer", "SEE …" → Grade 10). About 23% of classes can be read this way; the rest show as "grade unknown".
  - **v2**: depends on concrete changes to the Abhyas app, and nothing before those changes ship has this data:
    - a `class_id` on each row of `sessions.csv`, so sessions link to their class (and its topic and grade). Today they can only be matched on teacher + school + subject + date, which is ambiguous when a teacher runs several classes in a day.
    - a **grade** field chosen when a class is created
    - an explicit **class mode** field (smartboard in classroom vs from home), replacing the inferred one
    - the **receiver school(s)** that joined each session. Sharing scope is "open" on every class, which does not record who joined.
- **BREAKING (for readers):** page locations and navigation change. Pages not kept as primary sections now live in `index-old.html`, reached through Archive.

## Capabilities

### New Capabilities
- `dashboard-structure`: which sections are primary, how the archive is reached, and the guarantee that archived content stays available.
- `class-delivery-kpis`: what counts as a class, and the KPIs and breakdowns computed from class records (by time period, teacher, school, municipality, subject, grade, day type, class mode, streamer/receiver role).
- `class-data-source`: ingesting the app's session, class and attendance exports and the lookup files, matching sessions to classes, the class held rule, inferred class mode and grade, cleaning rules (test accounts, short and unfinished sessions, missing school), and reconciliation against manually logged counts.

### Modified Capabilities
<!-- None: no existing specs in openspec/specs/. -->

## Impact

- **Files**: new `index.html` (the stakeholder dashboard); the current `index.html` renamed to `index-old.html`; the `map/` assets used by the reach page; new data files for the app exports and the lookups.
- **Process**: the weekly update (`abhyas-weekly-update` skill) must switch from typing class counts into prose to refreshing the exports and lookups.
- **Teacher payments**: payments are currently calculated from the manual counts. For Oct 30 – Nov 5, 81 classes were logged by hand, but `sessions.csv` and `attendance.csv` both show 59 sessions (all 59 are classes held under the rule above) and `classes.csv` shows 56 classes created. All three app exports agree with each other, so the extra ~22 classes most likely ran outside the app (for example home classes on other tools). The source-of-truth and class-counting rules must be settled before KPIs or payments rely on the exports.
- **Product dependency (v2)**: the Abhyas app must add `class_id` to sessions, a grade field at class creation, a class mode field, and receiver school(s) per session.
- **Privacy**: all three exports identify teachers by personal email. The dashboard shows display names only and does not publish raw export rows.

## Open Questions

- ~~Source of truth for class counts~~ Decided Nov 27, 2026: **teacher payments stay on the manual counts**. The app-based KPIs are for reporting, and the reconciliation table keeps showing the gap.
- Does a created class that never ran (session count 0) mean cancelled, rescheduled, or test data?
- Which classes are payment-eligible (including classes with no student log-ins): the team will decide; the dashboard does not compute it.
- Confirm the 5-minute class held threshold and the school-hours window used to infer class mode. No student log-ins may be a better sign of a smartboard class than start time.
- ~~When does a school count as "onboarded"~~ Decided Nov 27, 2026: **when its school account is created in the Abhyas app** (16 schools, matching the admin panel).
- Grade for receiver classes and mixed-grade classes: record the streamer's grade only, or each receiver's grade; a single grade or a range?
- ~~Marketing reports and implementation issues~~ Decided Nov 27, 2026: both archived.
