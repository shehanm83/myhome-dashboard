# Feature Specification: Budget Panel with PIN Protection

**Feature Branch**: `002-budget-panel`
**Created**: 2025-12-29
**Status**: Draft
**Input**: User description: "Build a budget panel with PIN code protection showing monthly budget categories (Grocery, Entertainment, Eat Out) with allocations and progress bars, mini trend graphs, utilities section with electricity bill history, and monthly overview chart"

## Clarifications

### Session 2025-12-29

- Q: How does spending data enter the system? → A: Backend database stores data, exposed via APIs. Dashboard is read-only; data entry handled by separate mobile app (`mobile/budget-app`).
- Q: How long does PIN unlocked state persist? → A: No persistence. Dashboard has global inactivity timeout (clock screen). PIN required every time the budget panel is accessed.
- Q: Are budget categories dynamic or fixed? → A: Fixed 3 categories only (Grocery, Entertainment, Eat Out) hardcoded in dashboard UI.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - View Monthly Budget Overview (Priority: P1)

As a household member, I want to see my monthly budget allocations and spending progress at a glance so I can understand my current financial position without needing to do calculations.

**Why this priority**: This is the core functionality of the panel. Without the ability to view budget categories and progress, the panel has no value. This delivers immediate insight into spending status.

**Independent Test**: Can be fully tested by displaying the budget panel with category cards showing allocation amounts and progress bars, delivering instant visibility into spending status.

**Acceptance Scenarios**:

1. **Given** the budget panel is unlocked, **When** I view the panel, **Then** I see the current month and year in the header with last updated timestamp
2. **Given** budget data exists for current month, **When** I view the category cards, **Then** I see Grocery, Entertainment, and Eat Out categories with progress bars showing spent/allocated amounts
3. **Given** a category has spending data, **When** I view that category card, **Then** the progress bar visually reflects the percentage of allocation spent

---

### User Story 2 - PIN Code Protection (Priority: P1)

As a household member, I want the budget panel protected by a PIN code so that sensitive financial information is not visible to casual observers or visitors.

**Why this priority**: Security and privacy are essential for financial data. Without PIN protection, users may not want to use the dashboard in shared spaces.

**Independent Test**: Can be fully tested by attempting to access the budget panel and verifying PIN entry is required before any financial data is displayed.

**Acceptance Scenarios**:

1. **Given** I am viewing the dashboard, **When** I navigate to the budget panel, **Then** I see a PIN entry screen before any budget data
2. **Given** I am on the PIN entry screen, **When** I enter the correct 4-digit PIN, **Then** the budget panel unlocks and displays financial data
3. **Given** I am on the PIN entry screen, **When** I enter an incorrect PIN, **Then** I see an error indication and can retry
4. **Given** I have entered incorrect PINs 5 times consecutively, **When** I try again, **Then** I am temporarily locked out for 5 minutes

---

### User Story 3 - View Category Spending Trends (Priority: P2)

As a household member, I want to see mini trend graphs under each budget category so I can understand spending patterns over recent months.

**Why this priority**: Trend data provides context beyond the current month, helping users identify patterns and make better decisions. However, the panel is still useful without trends.

**Independent Test**: Can be fully tested by displaying mini trend graphs under each category card showing the last 3-5 months of spending history.

**Acceptance Scenarios**:

1. **Given** historical spending data exists, **When** I view a budget category card, **Then** I see a mini trend graph showing spending for the last 5 months
2. **Given** insufficient historical data (less than 2 months), **When** I view the trend graph, **Then** I see available data points or a message indicating limited history

---

### User Story 4 - View Utilities Section (Priority: P2)

As a household member, I want to see my electricity bill history so I can track utility costs and identify unusual changes.

**Why this priority**: Utilities tracking adds significant value to overall household budget awareness but is supplementary to core budget categories.

**Independent Test**: Can be fully tested by displaying the utilities section with the last electricity bill amount and a 5-month usage graph.

**Acceptance Scenarios**:

1. **Given** electricity bill data exists, **When** I view the utilities section, **Then** I see the most recent electricity bill amount in SEK
2. **Given** historical electricity data exists, **When** I view the utilities graph, **Then** I see a 5-month electricity usage/cost graph

---

### User Story 5 - View Monthly Overview Chart (Priority: P3)

As a household member, I want to see a monthly overview chart showing the last 5 months so I can understand overall spending trends across all categories.

**Why this priority**: The overview chart provides valuable aggregate insights but is lower priority since individual category views already provide spending visibility.

**Independent Test**: Can be fully tested by displaying a chart showing combined spending across all categories for the last 5 months.

**Acceptance Scenarios**:

1. **Given** historical budget data exists, **When** I view the monthly overview section, **Then** I see a chart displaying total spending per category for the last 5 months
2. **Given** the overview chart is displayed, **When** I compare months, **Then** I can visually distinguish spending by category (stacked or grouped visualization)

---

### Edge Cases

- What happens when there is no budget data for the current month? Display zero values with empty progress bars and a prompt to set up budget allocations.
- What happens when the user forgets their PIN? Provide a recovery mechanism through the main dashboard settings (requires separate authentication).
- What happens when budget allocation is exceeded (overspending)? Show progress bar at 100% with visual warning indicator (color change) and display the overspent amount.
- What happens when electricity bill data is unavailable? Show "No data available" message in the utilities section.
- How does the panel handle a new month transition? Automatically display the new month with fresh progress (zero spent) against existing allocations, carrying forward allocation values from the previous month.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST require a 4-digit PIN entry before displaying any budget data
- **FR-002**: System MUST temporarily lock the budget panel for 5 minutes after 5 consecutive failed PIN attempts
- **FR-003**: System MUST display the current month/year and last updated timestamp in the panel header
- **FR-004**: System MUST show exactly three hardcoded budget category cards: Grocery, Entertainment, and Eat Out
- **FR-005**: Each category card MUST display the category name, allocation amount, spent amount, and a visual progress bar
- **FR-006**: System MUST display amounts in SEK currency format
- **FR-007**: System MUST show mini trend graphs under each category card displaying the last 5 months of spending
- **FR-008**: System MUST display a utilities section showing the most recent electricity bill amount
- **FR-009**: System MUST show a 5-month electricity usage/cost graph in the utilities section
- **FR-010**: System MUST display a monthly overview chart showing the last 5 months of spending across all categories
- **FR-011**: System MUST visually indicate when a budget category is overspent (spending exceeds allocation)
- **FR-012**: System MUST require PIN entry every time the budget panel is accessed (no persistent unlock; follows dashboard's global inactivity timeout to clock screen)
- **FR-013**: System MUST fetch budget data (allocations, spending, electricity) from backend APIs (read-only panel; data entry via mobile app)
- **FR-014**: System MUST automatically transition to the new month, resetting spent amounts while preserving allocations

### Key Entities

- **Budget Category**: Represents a spending category (Grocery, Entertainment, Eat Out) with monthly allocation and spent amounts
- **Monthly Budget**: Contains all category allocations and spending for a specific month/year
- **Electricity Record**: Contains electricity bill amount and usage data for a specific month
- **PIN Configuration**: Stores the hashed PIN code for panel access protection
- **Spending Transaction**: Individual spending entries that contribute to category totals

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can view their complete budget status within 3 seconds of entering the correct PIN
- **SC-002**: Budget progress bars accurately reflect spending percentage with less than 1% visual deviation
- **SC-003**: Panel displays correctly on dashboard without horizontal scrolling or content overflow
- **SC-004**: Users can identify overspending situations within 2 seconds through clear visual indicators
- **SC-005**: All historical graphs render correctly with available data points within 2 seconds
- **SC-006**: PIN entry interface is accessible and usable, allowing entry within 5 seconds
- **SC-007**: 95% of users can understand their budget status at a glance without additional interaction

## Assumptions

- The dashboard has a global inactivity timeout that transitions to a clock screen
- SEK (Swedish Krona) is the appropriate currency for this household
- Budget data is managed via the mobile app (`mobile/budget-app`) and stored in a backend database with API access
- The dashboard supports displaying visual components like progress bars and charts
- 5 months of historical data is sufficient for meaningful trend analysis
- The three categories (Grocery, Entertainment, Eat Out) are fixed/hardcoded in the dashboard UI
- Electricity is the primary utility to track; other utilities may be added in future iterations
