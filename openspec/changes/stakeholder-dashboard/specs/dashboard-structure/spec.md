# Spec Delta

## Purpose

Defines how the Abhyas stakeholder dashboard is organized for leadership and the internal team: which sections are primary, how archived content is reached, and how the previous dashboard is preserved.

## ADDED Requirements

### Requirement: Dashboard entry point
The stakeholder dashboard SHALL be served as `index.html` at the repository root, so the existing dashboard link opens the new dashboard.

#### Scenario: Opening the dashboard link
- **WHEN** a reader opens the dashboard's usual URL
- **THEN** the new stakeholder dashboard loads, starting on the Home section

### Requirement: Primary sections
The dashboard SHALL offer exactly these primary sections in its main navigation, in this order: Home, Monthly Payment to Teachers, Sales, Weekly Meeting Minutes, Abhyas Reach, Product Roadmap. It SHALL also offer an Archive entry. Marketing and the Implementation Issues Log are archived (decided Nov 27, 2026).

#### Scenario: Navigation shows the primary sections
- **WHEN** a reader looks at the main navigation
- **THEN** it lists the six primary sections in the order above, followed by Archive, and no other sections

#### Scenario: Switching sections
- **WHEN** a reader selects a primary section
- **THEN** that section's content is shown without leaving `index.html`

### Requirement: Section deep links
Each primary section SHALL have a stable URL fragment, so a link to a section opens that section directly.

#### Scenario: Opening a shared section link
- **WHEN** a reader opens `index.html#sales`
- **THEN** the Sales section is shown

#### Scenario: Unknown fragment
- **WHEN** a reader opens `index.html` with a fragment that names no section
- **THEN** the Home section is shown

### Requirement: Previous dashboard preserved
The previous dashboard SHALL be kept as `index-old.html`, with every one of its pages still present and readable.

#### Scenario: Old dashboard still works
- **WHEN** a reader opens `index-old.html`
- **THEN** the previous dashboard loads with all of its pages and navigation

### Requirement: Archive section
The Archive section SHALL list every page of the previous dashboard that is not a primary section, and each entry SHALL open that page in `index-old.html`.

#### Scenario: Opening an archived page
- **WHEN** a reader selects "Implementation Issues Log" in the Archive section
- **THEN** `index-old.html` opens showing that page

#### Scenario: Nothing is lost
- **WHEN** the Archive list is compared with the previous dashboard's pages
- **THEN** every previous page appears either as a primary section's source or as an Archive entry

### Requirement: Access gate
The new dashboard SHALL require the same password as the previous dashboard before showing content, and SHALL keep a reader signed in across both files for the browser session.

#### Scenario: Password required
- **WHEN** a reader opens `index.html` without having entered the password in this browser session
- **THEN** a password prompt is shown and no dashboard content is visible until the correct password is entered

#### Scenario: Moving into the archive
- **WHEN** a signed-in reader opens an Archive entry
- **THEN** `index-old.html` opens without asking for the password again

### Requirement: Data freshness label
The Home section SHALL show when the class data was last refreshed and the period it covers.

#### Scenario: Freshness shown
- **WHEN** a reader views Home
- **THEN** the date of the latest data refresh and the date range of included sessions are visible

### Requirement: Readable on phones
Every primary section SHALL be usable on a phone-width screen without horizontal page scrolling.

#### Scenario: Phone width
- **WHEN** the dashboard is viewed at 375 px wide
- **THEN** all content in the current section is reachable by vertical scrolling only, with wide tables scrolling inside their own container
