# Tasks: Budget Panel with PIN Protection

**Input**: Design documents from `/specs/002-budget-panel/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/

**Tests**: Tests are NOT explicitly requested in the specification. Implementation tasks only.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Backend**: `backend/src/`, `backend/tests/`
- **UI**: `ui/src/`, `ui/tests/`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Database models and schema setup for budget feature

- [x] T001 [P] Create BudgetCategory model in backend/src/models/budget.py
- [x] T002 [P] Create MonthlyAllocation model in backend/src/models/budget.py
- [x] T003 [P] Create Transaction model in backend/src/models/budget.py
- [x] T004 [P] Create ElectricityBill model in backend/src/models/budget.py
- [x] T005 Export new models in backend/src/models/__init__.py
- [x] T006 Add seed data function for 3 fixed budget categories (grocery, entertainment, eat_out) in backend/src/models/budget.py
- [x] T007 Run database initialization to create new tables

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: PIN lockout feature and API schemas that MUST be complete before user story implementation

**CRITICAL**: No user story work can begin until this phase is complete

- [x] T008 Extend ProtectedViewConfig model with failed_attempts and locked_until fields in backend/src/models/protected_view.py
- [x] T009 Create budget Pydantic schemas (CategorySummary, ElectricitySummary, MonthlyTotal, BudgetSummaryResponse) in backend/src/schemas/budget.py
- [x] T010 Create lockout response schemas (LockoutResponse, extended VerifyPinResponse) in backend/src/schemas/protected.py
- [x] T011 Update PinService.verify_view_pin() to implement lockout logic (5 attempts, 5 min lockout) in backend/src/services/pin_service.py
- [x] T012 Update /protected/{view_name}/verify endpoint to return lockout info and return 429 when locked in backend/src/api/routes/protected.py
- [x] T013 Update PinDialog to display lockout message and remaining time in ui/src/components/pin_dialog.py

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - View Monthly Budget Overview (Priority: P1) MVP

**Goal**: Display budget panel with 3 category cards showing allocation, spent amount, and progress bar

**Independent Test**: Navigate to budget panel, enter PIN, verify 3 category cards display with progress bars and amounts

### Implementation for User Story 1

- [x] T014 [P] [US1] Create budget summary aggregation service in backend/src/services/budget_service.py
- [x] T015 [P] [US1] Create /budget/summary endpoint in backend/src/api/routes/budget.py
- [x] T016 [US1] Register budget router in backend/src/api/__init__.py
- [x] T017 [P] [US1] Create ThemedProgressBar component with color thresholds (green/yellow/red/purple) in ui/src/components/progress_bar.py
- [x] T018 [P] [US1] Create BudgetCard component using GlassCard with progress bar in ui/src/components/budget_card.py
- [x] T019 [US1] Create BudgetView with header (month/year, last updated) and 3 category cards in ui/src/views/budget_view.py
- [x] T020 [US1] Add get_budget_summary() method to APIClient in ui/src/services/api_client.py
- [x] T021 [US1] Wire BudgetView to fetch data on activation via APIClient in ui/src/views/budget_view.py
- [x] T022 [US1] Register budget view with ProtectedView wrapper in main app (ui/src/main.py or equivalent)
- [x] T023 [US1] Add overspending visual indicator (>100% shows purple bar and overspent amount) in ui/src/components/progress_bar.py

**Checkpoint**: User Story 1 complete - budget panel displays 3 categories with progress bars

---

## Phase 4: User Story 2 - PIN Code Protection (Priority: P1)

**Goal**: Require PIN entry every time budget panel is accessed, with lockout after 5 failed attempts

**Independent Test**: Navigate to budget panel, verify PIN dialog appears, test wrong PIN shows error, test lockout after 5 failures

### Implementation for User Story 2

- [x] T024 [US2] Ensure ProtectedView wrapper locks view on every deactivation (remove session persistence) in ui/src/views/protected_view.py
- [x] T025 [US2] Update PinDialog to show remaining attempts after failed verification in ui/src/components/pin_dialog.py
- [x] T026 [US2] Add lockout timer display showing remaining seconds until unlock in ui/src/components/pin_dialog.py
- [x] T027 [US2] Handle 429 lockout response in ProtectedView._on_pin_entered() in ui/src/views/protected_view.py

**Checkpoint**: User Story 2 complete - PIN protection with lockout fully functional

---

## Phase 5: User Story 3 - View Category Spending Trends (Priority: P2)

**Goal**: Display mini trend graphs under each category card showing last 5 months spending

**Independent Test**: View budget panel, verify each category card shows a mini bar chart with 5 months of data

### Implementation for User Story 3

- [x] T028 [P] [US3] Create MiniSparkline component using QPainter for simple bar chart in ui/src/components/mini_chart.py
- [x] T029 [US3] Update BudgetCard to include MiniSparkline below progress bar in ui/src/components/budget_card.py
- [x] T030 [US3] Pass history data from BudgetSummaryResponse to each BudgetCard in ui/src/views/budget_view.py
- [x] T031 [US3] Handle edge case: insufficient historical data (<2 months) shows available data or message in ui/src/components/mini_chart.py

**Checkpoint**: User Story 3 complete - trend graphs visible under each category

---

## Phase 6: User Story 4 - View Utilities Section (Priority: P2)

**Goal**: Display electricity bill section with latest bill and 5-month usage graph

**Independent Test**: View budget panel, scroll to utilities section, verify latest bill amount and bar chart visible

### Implementation for User Story 4

- [x] T032 [P] [US4] Create UtilitiesSection component with latest bill display and chart in ui/src/components/utilities_section.py
- [x] T033 [US4] Create electricity history bar chart using MiniSparkline (reuse from US3) in ui/src/components/utilities_section.py
- [x] T034 [US4] Add UtilitiesSection to BudgetView layout below category cards in ui/src/views/budget_view.py
- [x] T035 [US4] Handle edge case: no electricity data shows "No data available" message in ui/src/components/utilities_section.py

**Checkpoint**: User Story 4 complete - utilities section displays electricity history

---

## Phase 7: User Story 5 - View Monthly Overview Chart (Priority: P3)

**Goal**: Display stacked/grouped bar chart showing all categories spending for last 5 months

**Independent Test**: View budget panel, scroll to monthly overview, verify chart shows 5 months with color-coded category bars

### Implementation for User Story 5

- [x] T036 [P] [US5] Create MonthlyOverviewChart component using QPainter for stacked bars in ui/src/components/monthly_overview_chart.py
- [x] T037 [US5] Implement color legend for categories (grocery=green, entertainment=blue, eat_out=orange) in ui/src/components/monthly_overview_chart.py
- [x] T038 [US5] Add MonthlyOverviewChart to BudgetView layout at bottom in ui/src/views/budget_view.py
- [x] T039 [US5] Pass monthly_totals data from BudgetSummaryResponse to chart in ui/src/views/budget_view.py

**Checkpoint**: User Story 5 complete - monthly overview chart fully functional

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Layout refinement, edge cases, and validation

- [x] T040 [P] Add SEK currency formatting helper function in ui/src/utils/formatting.py
- [x] T041 Apply SEK formatting to all displayed amounts in budget_card.py and utilities_section.py
- [x] T042 [P] Handle API error states with user-friendly messages in BudgetView
- [x] T043 Add loading state while fetching budget data in ui/src/views/budget_view.py
- [x] T044 Verify responsive layout fits dashboard screen without scrolling in ui/src/views/budget_view.py
- [x] T045 Add navigation entry for "budget" view in nav bar (if not already present)
- [ ] T046 Run full integration test: PIN entry → budget display → all sections render correctly

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3-7)**: All depend on Foundational phase completion
  - US1 and US2 are both P1 priority but can proceed in parallel
  - US3 and US4 are both P2 priority, can proceed in parallel after US1/US2
  - US5 is P3 priority, can start after foundational
- **Polish (Phase 8)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational - Core budget display
- **User Story 2 (P1)**: Can start after Foundational - PIN lockout (uses existing PIN infrastructure)
- **User Story 3 (P2)**: Depends on US1 (needs BudgetCard component to extend)
- **User Story 4 (P2)**: Can start after Foundational - Independent utilities section
- **User Story 5 (P3)**: Can start after Foundational - Independent overview chart

### Within Each User Story

- Backend tasks before UI tasks that depend on them
- Components before views that use them
- Core implementation before integration

### Parallel Opportunities

**Phase 1 (Setup)**:
- T001, T002, T003, T004 can all run in parallel (separate model classes)

**Phase 2 (Foundational)**:
- T009, T010 can run in parallel (separate schema files)

**Phase 3 (US1)**:
- T014, T015 (backend) can run parallel to T017, T018 (UI components)

**Phase 5 (US3)**:
- T028 (MiniSparkline) independent, can start immediately after foundational

**Phase 6 (US4)**:
- T032 (UtilitiesSection) independent, can start immediately after foundational

**Phase 7 (US5)**:
- T036 (MonthlyOverviewChart) independent, can start immediately after foundational

---

## Parallel Example: After Foundational Phase

```bash
# Developer A: User Story 1 (Budget Display)
Task: T014 - Create budget summary aggregation service
Task: T017 - Create ThemedProgressBar component
Task: T018 - Create BudgetCard component

# Developer B: User Story 2 (PIN Lockout)
Task: T024 - Ensure ProtectedView locks on deactivation
Task: T025 - Update PinDialog remaining attempts display

# Developer C: User Story 3 (Trend Charts)
Task: T028 - Create MiniSparkline component
```

---

## Implementation Strategy

### MVP First (User Story 1 + 2)

1. Complete Phase 1: Setup (models)
2. Complete Phase 2: Foundational (lockout, schemas)
3. Complete Phase 3: User Story 1 (budget display)
4. Complete Phase 4: User Story 2 (PIN lockout)
5. **STOP and VALIDATE**: Budget panel displays with PIN protection
6. Deploy/demo MVP

### Incremental Delivery

1. MVP: Setup + Foundational + US1 + US2 → Core budget panel with security
2. Add US3 (Trends) → Enhanced category insights
3. Add US4 (Utilities) → Electricity tracking
4. Add US5 (Overview) → Monthly comparison chart
5. Polish → Final refinements

---

## Summary

| Phase | Tasks | Description |
|-------|-------|-------------|
| Setup | T001-T007 | Database models for budget feature |
| Foundational | T008-T013 | PIN lockout and API schemas |
| US1 (P1) | T014-T023 | Monthly budget overview display |
| US2 (P1) | T024-T027 | PIN protection with lockout |
| US3 (P2) | T028-T031 | Category spending trend graphs |
| US4 (P2) | T032-T035 | Utilities section with electricity |
| US5 (P3) | T036-T039 | Monthly overview chart |
| Polish | T040-T046 | Formatting, error handling, validation |

**Total Tasks**: 46
**MVP Tasks**: 27 (Phases 1-4)
**Post-MVP Tasks**: 19 (Phases 5-8)

---

## Notes

- All models inherit from `Base`, `UUIDMixin`, `TimestampMixin` per existing patterns
- Use existing `GlassCard`, `ThemeManager`, `BaseView` components
- "budget" is already in `ProtectedViewConfig.VALID_VIEWS`
- Charts use QPainter for lightweight rendering (no external dependencies)
- Currency: SEK (Swedish Krona) with space as thousands separator
