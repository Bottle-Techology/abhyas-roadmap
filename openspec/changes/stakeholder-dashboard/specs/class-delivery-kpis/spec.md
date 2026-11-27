# Spec Delta

## Purpose

Defines the class-delivery and growth KPIs the stakeholder dashboard shows, and the breakdowns leadership and the internal team use to see how many classes Abhyas runs, where, by whom, and in what form.

## ADDED Requirements

### Requirement: Headline scorecard
Home SHALL show headline KPIs for: total live classes, live classes this week, schools onboarded, municipalities onboarded, and active teachers. Each SHALL show its overall value and its change in the latest week.

#### Scenario: Scorecard values
- **WHEN** a reader views Home
- **THEN** each headline KPI shows an overall value and a "this week" change, with the week's dates stated

#### Scenario: Target comparison
- **WHEN** a KPI has a target (weekly classes: 20 per week; municipalities: 20 for FY 2083–84)
- **THEN** the KPI shows progress against that target

### Requirement: Platform totals
Home SHALL show the Abhyas admin panel's platform totals (teachers, verified teachers, students, schools, pending schools, municipalities, classes created, live now, finished, canceled, recommendations, open reports) with the date they were taken, labelled as raw app counts distinct from the live-class KPIs.

#### Scenario: Totals shown with their date
- **WHEN** a reader views Home and platform totals are available
- **THEN** each total is shown with the "as of" date and a note that these are raw app counts

#### Scenario: Totals disagree with exports
- **WHEN** a refresh finds the total teachers, schools or classes differ from the matching app export row count
- **THEN** the refresh reports a warning naming the total and both values

### Requirement: Week definition
KPIs reported per week SHALL use weeks running Friday through Thursday in Nepal time, labelled by their start and end dates.

#### Scenario: Session on a Thursday evening
- **WHEN** a session starts at 19:00 Nepal time on Thursday Nov 5, 2026
- **THEN** it counts in the week of Oct 30 – Nov 5, 2026

### Requirement: Week-by-week trend
Home SHALL show live classes, schools onboarded and municipalities onboarded week by week from the first week with data to the latest week.

#### Scenario: Weekly trend shown
- **WHEN** a reader views the trend
- **THEN** each week appears with its live class count, and cumulative schools and municipalities onboarded as of that week

#### Scenario: Week with no classes
- **WHEN** a week has no live classes (for example during Dashain)
- **THEN** that week appears with a count of zero rather than being skipped

### Requirement: Breakdown by dimension
The dashboard SHALL break live classes down by teacher, school, municipality, subject, grade, and topic. Each breakdown SHALL be available both overall and for a chosen week.

#### Scenario: Breakdown by teacher for one week
- **WHEN** a reader chooses the week Oct 30 – Nov 5, 2026 and the teacher breakdown
- **THEN** each teacher with live classes that week is listed with their count, by display name

#### Scenario: Unknown value
- **WHEN** a live class has no known grade or topic
- **THEN** it is counted under "Unknown" in that breakdown, so breakdown totals equal the live class total

### Requirement: Day-type KPIs
The dashboard SHALL count live classes separately by day type: weekday, Saturday, Sunday, and public holiday. A class on a public holiday SHALL count as a holiday class whatever day of the week it falls on.

#### Scenario: Sunday class
- **WHEN** a live class runs on a Sunday that is not a public holiday
- **THEN** it counts as a Sunday class

#### Scenario: Holiday on a weekday
- **WHEN** a live class runs on a Tuesday listed in the holiday calendar
- **THEN** it counts as a holiday class, not a weekday class

### Requirement: Class mode KPIs
The dashboard SHALL count live classes separately as "smartboard in class" and "from home". While class mode is inferred rather than recorded, the dashboard SHALL label these counts as estimated.

#### Scenario: Estimated label
- **WHEN** class mode comes from the inference rule rather than a recorded field
- **THEN** the class mode KPIs are labelled "estimated" with a short explanation of the rule

### Requirement: Streamer and receiver KPIs
The dashboard SHALL show the number of streamer schools and receiver schools. Live classes per receiver school SHALL be shown once the app records which receiver schools joined each session; until then the dashboard SHALL state that this data is not yet recorded.

#### Scenario: Receiver data not yet available
- **WHEN** the session data has no receiver school field
- **THEN** streamer and receiver school counts are shown from the schools list, and per-receiver class counts show "not recorded yet"

### Requirement: Scheduled versus held
The dashboard SHALL show how many created classes were held and how many never ran, overall and per week of creation.

#### Scenario: Class never ran
- **WHEN** a created class has a session count of zero
- **THEN** it counts as scheduled but not held

### Requirement: Excluded session counts
The dashboard SHALL show, alongside the live class total, the counts of short sessions and of sessions with no live attendees, so excluded activity stays visible.

#### Scenario: Recorded session without attendees
- **WHEN** a session ran 45 minutes with zero attendees
- **THEN** it is not counted as a live class and is counted under "recorded, no live attendees"

### Requirement: Attendance KPIs
The dashboard SHALL show total student attendances and average attendees per live class, overall and per week.

#### Scenario: Average attendees
- **WHEN** a week has 10 live classes with 50 attendees in total
- **THEN** the average attendees per live class for that week is 5

### Requirement: Teacher privacy
The dashboard SHALL identify teachers only by display name and SHALL NOT show teacher email addresses.

#### Scenario: Teacher with no display name
- **WHEN** a teacher's email has no entry in the teacher lookup
- **THEN** the teacher is shown as "Unnamed teacher" and their email does not appear anywhere in the dashboard
