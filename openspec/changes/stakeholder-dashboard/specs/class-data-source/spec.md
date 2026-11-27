# Spec Delta

## Purpose

Defines where the dashboard's class data comes from, how raw Abhyas app exports are cleaned and classified into live classes, and how the result is refreshed and reconciled with manually logged counts.

## ADDED Requirements

### Requirement: App exports as inputs
The class data SHALL be built from three Abhyas app exports: a sessions export (one row per session with a unique session ID), a classes export (one row per created class), and an attendance export. The sessions export SHALL be the source of truth for which sessions happened.

#### Scenario: Session counted once
- **WHEN** a session ID appears in the sessions export
- **THEN** it is counted as exactly one session, however many times it appears

#### Scenario: Missing export
- **WHEN** a refresh is run without the sessions export
- **THEN** the refresh fails with a message naming the missing file, and the published dashboard data is left unchanged

### Requirement: Maintained lookups
The class data SHALL use maintained lookup files: a schools list (school name, municipality, role as streamer or receiver, onboarding date), a teachers list (email, display name), and a holiday calendar (date, holiday name).

#### Scenario: School missing from the schools list
- **WHEN** a session's school is not in the schools list
- **THEN** the session is still counted, its municipality shows as "Unknown", and the refresh reports the unmatched school name

### Requirement: Nepal time
All session dates and times SHALL be converted to Nepal time (UTC+5:45) before assigning days, weeks, day types or class mode.

#### Scenario: Late-evening UTC timestamp
- **WHEN** a session starts at 2026-11-05 19:00 UTC
- **THEN** it is treated as starting at 00:45 on Friday Nov 6, 2026 Nepal time

### Requirement: Live class rule
A session SHALL count as a live class when it lasted at least 20 minutes and had at least one attendee. Sessions under 5 minutes SHALL be excluded entirely. The 20-minute and 5-minute thresholds SHALL be set in a single configurable place.

#### Scenario: Normal class
- **WHEN** a session lasted 45 minutes with 12 attendees
- **THEN** it counts as a live class

#### Scenario: Short session
- **WHEN** a session lasted 12 minutes with 3 attendees
- **THEN** it is not a live class and counts as a short session

#### Scenario: Very short session
- **WHEN** a session lasted 3 minutes
- **THEN** it is excluded and appears in no KPI

#### Scenario: No attendees
- **WHEN** a session lasted 50 minutes with zero attendees
- **THEN** it is not a live class and counts as "recorded, no live attendees"

### Requirement: Test and unattributed sessions
Sessions by test accounts SHALL be excluded from every KPI. Test accounts SHALL be listed in one configurable place, and addresses at disposable test domains such as `yopmail.com` SHALL be treated as test accounts. Sessions with no school SHALL be counted under "Unknown school".

#### Scenario: Test account
- **WHEN** a session's teacher email is `abhyasteacher10@yopmail.com`
- **THEN** the session is excluded from all KPIs

### Requirement: Inferred class mode
Until the app records class mode, a live class SHALL be classified as "smartboard in class" when it starts between 10:00 and 16:00 Nepal time on a school day (Sunday to Friday, not a public holiday), and as "from home" otherwise. The window and school days SHALL be configurable. A recorded class mode SHALL take precedence over the inferred one.

#### Scenario: School-hours class
- **WHEN** a live class starts at 11:15 on a Monday that is not a holiday
- **THEN** its class mode is "smartboard in class (estimated)"

#### Scenario: Evening class
- **WHEN** a live class starts at 18:30 on a Wednesday
- **THEN** its class mode is "from home (estimated)"

#### Scenario: Recorded mode present
- **WHEN** a session row includes a recorded class mode
- **THEN** that recorded mode is used and the class is not labelled as estimated

### Requirement: Linking sessions to classes
Each session SHALL be linked to its created class by class ID when the sessions export provides one. Otherwise it SHALL be linked by matching teacher, school, subject and Nepal-time date, and only when exactly one created class matches. Unlinked sessions SHALL have unknown topic and grade.

#### Scenario: Unambiguous match
- **WHEN** a session has no class ID and exactly one created class shares its teacher, school, subject and date
- **THEN** the session takes that class's topic and grade

#### Scenario: Ambiguous match
- **WHEN** two created classes share the session's teacher, school, subject and date
- **THEN** the session is left unlinked, with topic and grade "Unknown"

### Requirement: Inferred grade
Until classes record a grade, a class's grade SHALL be read from its name when the name states one ("Class 12, Computer" → Grade 12) or names the SEE exam (→ Grade 10). Otherwise the grade SHALL be unknown. A recorded grade SHALL take precedence.

#### Scenario: Grade in name
- **WHEN** a class is named "Class 9, Computer"
- **THEN** its grade is 9

#### Scenario: Topic-only name
- **WHEN** a class is named "Indices"
- **THEN** its grade is unknown

### Requirement: Published data excludes personal details
The data embedded in the published dashboard SHALL contain only aggregated or display-name values. Raw export rows and teacher email addresses SHALL NOT be published.

#### Scenario: Inspecting the page source
- **WHEN** someone views the source of the published `index.html`
- **THEN** no teacher email address appears in it

### Requirement: Repeatable refresh
Refreshing the class data from new exports SHALL be a single documented step that rebuilds every class KPI. It SHALL produce identical output when run twice on the same inputs.

#### Scenario: Weekly refresh
- **WHEN** the team places new exports in the data folder and runs the refresh
- **THEN** all class KPIs and the data freshness label update to reflect the new exports

#### Scenario: Re-running a refresh
- **WHEN** the refresh is run twice with unchanged inputs
- **THEN** the dashboard data is byte-for-byte identical after both runs

### Requirement: Reconciliation report
Each refresh SHALL report, for every week with a manually logged class count, the manual count beside the app-based live class count and the difference.

#### Scenario: Week with a gap
- **WHEN** the manual log has 81 classes for Oct 30 – Nov 5, 2026 and the app data has 58 live classes
- **THEN** the report lists that week with 81, 58, and a difference of 23
