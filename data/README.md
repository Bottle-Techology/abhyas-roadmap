# Dashboard class data

The Home section of `index.html` reads `class-data.js`, which is generated from the files in this folder by `scripts/build_class_data.py`. Never edit `class-data.js` by hand.

## Weekly refresh

1. Download the latest exports from the Abhyas app and save them in `data/private/` with these exact names:
   - `sessions.csv`: one row per session (`session_id`, `teacher_email`, `school_name`, `subject`, `started_at`, `ended_at`, `duration_minutes`, `attendee_count`, …)
   - `classes.csv`: one row per created class (`class_name`, `teacher`, `school`, `subject`, `session_count`, `created_date`, …)
   - `attendance.csv` (optional): attendance per session
2. Add any new teacher to `data/private/teachers.csv` and any new school to `data/schools.csv`. The script warns about schools it does not know.
3. Add the week's manual class count to `data/manual-weekly.csv` if one was logged.
4. Run:
   ```
   python3 scripts/build_class_data.py
   ```
5. Read the reconciliation table it prints (also saved to `data/reconciliation.csv`). Large differences mean classes ran outside the app or were not logged.
6. Commit `class-data.js`, `data/reconciliation.csv`, and any lookup changes. The files in `data/private/` are never committed.

To check the rules after changing the script: `python3 scripts/test_build_class_data.py`.

## Files

| File | Committed | What it is |
|---|---|---|
| `private/sessions.csv`, `private/classes.csv`, `private/attendance.csv` | no (gitignored) | App exports. They contain teacher emails. |
| `private/teachers.csv` | no (gitignored) | Teacher email → display name. `source` is `payments` (name from the payment tables), `email-check` (guessed from the email, please confirm), `unknown` (shown as "Unnamed teacher") or `test-account`. |
| `schools.csv` | yes | School name exactly as in the app, short name, municipality, role (`streamer`, `receiver`, `local`), status (`active`, `onboarded`, `onboarding`, `inactive`), and onboarding date. A school counts as onboarded once it has an Abhyas app account (`account_in_app` = yes; checked against `private/schools.csv` when present), whatever its status. The onboarding date is the creation date of the school's admin account in `private/users.csv` when that export is present, otherwise `onboarded_on`; a school with neither is counted from the latest week only. |
| `municipalities.csv` | yes | Municipalities with a signed agreement, whether each counts toward the FY target, and `map_id` (`District|Name` in the reach map's boundaries) so it is shaded on the map. |
| `holidays.csv` | yes | Public holidays, one row per day, plus school holiday periods with an `end_date` (e.g. Dashain–Tihar, Oct 9 – Nov 18, 2026). Every day in a period counts as a holiday (class mode "from home"), and periods are shaded on the Home charts. Dates marked "verify" should be checked against the official Nepal Government holiday list. |
| `manual-weekly.csv` | yes | Class counts from the weekly updates, used for reconciliation only. |
| `platform-totals.json` | yes | The list of "Platform totals" shown on Home, with admin panel figures and an `as_of` date. The script replaces every total the exports cover (teachers, verified teachers, students, schools, pending schools, municipalities from municipality admin accounts, classes total/finished/canceled) with counts from `private/users.csv`, `private/schools.csv` and `private/classes.csv`. Every total shown comes from the exports; a total they do not cover is not shown. Each total except students opens a paginated, searchable list of its records on Home (teachers, schools, municipality accounts, finished and canceled classes; no emails). Students are not listed by name because most are minors. |
| `private/users.csv`, `private/schools.csv` | no (gitignored) | Optional app exports, used only for that cross-check. |
| `config.json` | yes | Rules: class held thresholds, weekly class target (35), school hours and days used to estimate class mode, test accounts, targets. |

## Rules (see `config.json`)

- **Class held:** a finished session of 5+ minutes, with or without student log-ins. Classes with no log-ins (usually watched on a classroom smartboard) are counted and also shown separately. Sessions under 5 minutes and sessions still running (no duration yet) are not counted.
- **Week:** Sunday to Saturday, Nepal time (UTC+5:45) (Friday–Thursday until Nov 27, 2026; set by `week_starts_on` in `config.json`).
- **Class mode (estimated):** starts 10:00–16:00 on Sunday–Friday and not a holiday → smartboard in class; otherwise from home. A `class_mode` column in the sessions export, once the app adds it, replaces the estimate.
- **Grade:** recorded by the app on each session and class since the Nov 27, 2026 exports ("Grade 10" → 10). Older exports fall back to reading it from class names ("Class 9, …", "SEE …" → 10).
- **Linking:** each session links to its class by `class_id` (all sessions have one since Nov 27, 2026); older exports match on teacher, school, subject and date.
- **Export formats:** the script accepts both the old and the Nov 27, 2026 column names. Newer exports give times already in Nepal time (no zone); older ones gave UTC. `students_joined` counts students only (the old `attendee_count` seemed to include the teacher), so "no student log-ins" rose from 189 to 283 with the new exports.
- **Deleted classes:** a session whose `class_id` is missing from the classes export belongs to a class deleted in the app, so it is not counted (the refresh lists each one).
- **Teacher names:** the app export's `teacher_name` is the source of truth (also for the payment tables); `private/teachers.csv` only fills gaps for older exports.
- **This week on Home:** the current Sunday–Saturday week, marked "in progress" until it ends, with the last full week shown alongside.

## EMIS education data (reach map)

`emis-data.js` holds public education figures from EMIS (CEHRD, emis.cehrd.gov.np) for the Abhyas Reach section. It refreshes the student and teacher counts of the reached schools and adds a profile for each signed and pipeline municipality: schools, public schools, schools with Grade 10, Grade 8–10 students (all and public), all students and teachers.

Refresh (needs internet; about 1–2 minutes):
```
python3 scripts/fetch_emis.py            # EMIS academic year 2083
python3 scripts/fetch_emis.py --year 2084
```

| File | Committed | What it is |
|---|---|---|
| `emis-schools.csv` | yes | Reached schools by EMIS code. Add a row when a new school goes on the map. |
| `emis-municipalities.csv` | yes | Municipalities to profile: EMIS municipality ID, reach-map ID (`District|Name`), sales stage. Update the stage when a municipality moves in the pipeline. |
