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
| `schools.csv` | yes | School name exactly as in the app, short name, municipality, role (`streamer`, `receiver`, `local`), status (`active`, `onboarded`, `onboarding`, `inactive`), and onboarding date. Only `active` and `onboarded` schools with a date count as onboarded. |
| `municipalities.csv` | yes | Municipalities with a signed agreement and whether each counts toward the FY target. |
| `holidays.csv` | yes | Public holidays. Dates marked "verify" should be checked against the official Nepal Government holiday list. |
| `manual-weekly.csv` | yes | Class counts from the weekly updates, used for reconciliation only. |
| `platform-totals.json` | yes | The 12 totals from the Abhyas admin panel (teachers, students, schools, classes…), copied by hand with an `as_of` date. Shown as "Platform totals" on Home. The script warns if teachers, schools or classes disagree with `private/users.csv`, `private/schools.csv` or `private/classes.csv`. |
| `private/users.csv`, `private/schools.csv` | no (gitignored) | Optional app exports, used only for that cross-check. |
| `config.json` | yes | Rules: live-class thresholds, school hours and days used to estimate class mode, test accounts, targets. |

## Rules (see `config.json`)

- **Live class:** 20+ minutes and at least 1 attendee. Under 5 minutes is ignored. 5–19 minutes counts as a short session. 20+ minutes with no attendees counts as "recorded, no live attendees".
- **Week:** Friday to Thursday, Nepal time (UTC+5:45).
- **Class mode (estimated):** starts 10:00–16:00 on Sunday–Friday and not a holiday → smartboard in class; otherwise from home. A `class_mode` column in the sessions export, once the app adds it, replaces the estimate.
- **Grade (estimated):** read from class names ("Class 9, …", "SEE …" → 10). A `grade` column in the classes export replaces the estimate. A session gets a grade and topic only when it matches exactly one created class with the same teacher, school, subject and date, or by `class_id` once the app adds it.
