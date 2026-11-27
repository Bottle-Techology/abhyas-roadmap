# Spec Delta

## Purpose

Defines the class-delivery and growth KPIs the stakeholder dashboard shows, and the breakdowns leadership and the internal team use to see how many classes Abhyas runs, where, by whom, and in what form.

## ADDED Requirements

### Requirement: Headline scorecard
Home SHALL show headline KPIs for: total classes held, classes held this week, schools onboarded, municipalities onboarded, and teachers who have taught (distinct teachers with at least one class held, with the number teaching in the latest week). Each SHALL show its overall value and its change in the latest week. A school SHALL count as onboarded once its account exists in the Abhyas app, whatever its activity status.

#### Scenario: Scorecard values
- **WHEN** a reader views Home
- **THEN** each headline KPI shows an overall value and a "this week" change, with the week's dates stated

#### Scenario: Target comparison
- **WHEN** a KPI has a target (weekly classes: 35 per week; municipalities: 20 for FY 2083–84)
- **THEN** the KPI shows progress against that target

### Requirement: Platform totals
Home SHALL show the Abhyas admin panel's platform totals (teachers, verified teachers, students, schools, pending schools, municipalities, classes created, finished, canceled, recommendations, open reports; the momentary "live now" count is not shown) with the date they were taken, labelled as raw app counts distinct from the classes held KPIs.

#### Scenario: Totals shown with their date
- **WHEN** a reader views Home and platform totals are available
- **THEN** each total is shown with the "as of" date and a note that these are raw app counts

#### Scenario: Totals disagree with exports
- **WHEN** a refresh finds the total teachers, schools or classes differ from the matching app export row count
- **THEN** the refresh reports a warning naming the total and both values

### Requirement: Week definition
KPIs reported per week SHALL use weeks running Sunday through Saturday in Nepal time, labelled by their start and end dates. (Revised Nov 27, 2026 from Friday–Thursday.)

#### Scenario: Session on a Saturday evening
- **WHEN** a session starts at 19:00 Nepal time on Saturday Nov 7, 2026
- **THEN** it counts in the week of Nov 1 – Nov 7, 2026

### Requirement: Week-by-week trend
Home SHALL show classes held, schools onboarded and municipalities onboarded week by week from the first week with data to the latest week.

#### Scenario: Weekly trend shown
- **WHEN** a reader views the trend
- **THEN** each week appears with its class held count, and cumulative schools and municipalities onboarded as of that week

#### Scenario: Week with no classes
- **WHEN** a week has no classes held (for example during Dashain)
- **THEN** that week appears with a count of zero rather than being skipped

### Requirement: Breakdown by dimension
The dashboard SHALL break classes held down by teacher, school, municipality, subject, grade, and topic. Each breakdown SHALL be available both overall and for a chosen week.

#### Scenario: Breakdown by teacher for one week
- **WHEN** a reader chooses the week Oct 30 – Nov 5, 2026 and the teacher breakdown
- **THEN** each teacher with classes held that week is listed with their count, by display name

#### Scenario: Unknown value
- **WHEN** a class held has no known grade or topic
- **THEN** it is counted under "Unknown" in that breakdown, so breakdown totals equal the class held total

### Requirement: Day-type KPIs
The dashboard SHALL count classes held separately by day type: weekday, Saturday, Sunday, and public holiday. A class on a public holiday SHALL count as a holiday class whatever day of the week it falls on.

#### Scenario: Sunday class
- **WHEN** a class held runs on a Sunday that is not a public holiday
- **THEN** it counts as a Sunday class

#### Scenario: Holiday on a weekday
- **WHEN** a class held runs on a Tuesday listed in the holiday calendar
- **THEN** it counts as a holiday class, not a weekday class

### Requirement: Class mode KPIs
The dashboard SHALL count classes held separately as "smartboard in class" and "from home". While class mode is inferred rather than recorded, the dashboard SHALL label these counts as estimated.

#### Scenario: Estimated label
- **WHEN** class mode comes from the inference rule rather than a recorded field
- **THEN** the class mode KPIs are labelled "estimated" with a short explanation of the rule

### Requirement: Streamer and receiver KPIs
The dashboard SHALL show the number of streamer schools and receiver schools. Classes held per receiver school SHALL be shown once the app records which receiver schools joined each session; until then the dashboard SHALL state that this data is not yet recorded.

#### Scenario: Receiver data not yet available
- **WHEN** the session data has no receiver school field
- **THEN** streamer and receiver school counts are shown from the schools list, and per-receiver class counts show "not recorded yet"

### Requirement: Scheduled versus held
The dashboard SHALL show how many created classes were held and how many never ran, overall and per week of creation.

#### Scenario: Class never ran
- **WHEN** a created class has a session count of zero
- **THEN** it counts as scheduled but not held

### Requirement: Classes without log-ins
The dashboard SHALL show how many classes held had no student log-ins, overall and for the latest week, explaining that these are usually classes watched on a classroom smartboard.

#### Scenario: Smartboard class
- **WHEN** a class held had zero attendees logged in
- **THEN** it is included in the class total and also counted under "no student log-ins"

### Requirement: Attendance KPIs
The dashboard SHALL show total student log-ins and average student log-ins per class held, overall and per week.

#### Scenario: Average attendees
- **WHEN** a week has 10 classes held with 50 attendees in total
- **THEN** the average student log-ins per class held for that week is 5

### Requirement: Teacher privacy
The dashboard SHALL identify teachers only by display name and SHALL NOT show teacher email addresses.

#### Scenario: Teacher with no display name
- **WHEN** a teacher's email has no entry in the teacher lookup
- **THEN** the teacher is shown as "Unnamed teacher" and their email does not appear anywhere in the dashboard
