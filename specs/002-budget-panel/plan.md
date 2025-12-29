# Implementation Plan: Budget Panel with PIN Protection

**Branch**: `002-budget-panel` | **Date**: 2025-12-29 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/002-budget-panel/spec.md`

## Summary

Build a PIN-protected budget panel displaying three fixed budget categories (Grocery, Entertainment, Eat Out) with progress bars and mini trend graphs, a utilities section with electricity bill history, and a monthly overview chart. The panel is read-only; data is fetched from backend APIs while data entry is handled by a separate mobile app.

## Technical Context

**Language/Version**: Python 3.12 (backend), Python 3.11+ (UI)
**Primary Dependencies**:
- Backend: FastAPI, SQLAlchemy 2.0, Pydantic 2.x, bcrypt
- UI: PySide6 6.8+, requests
**Storage**: SQLite via SQLAlchemy (existing database)
**Testing**: pytest, pytest-asyncio (backend), pytest-qt (UI)
**Target Platform**: Linux (Raspberry Pi dashboard display)
**Project Type**: Web application (backend API + desktop UI)
**Performance Goals**: Panel loads within 3 seconds of PIN entry, graphs render within 2 seconds
**Constraints**: Read-only panel (no data entry); PIN required every access; fixed 3 categories
**Scale/Scope**: Single household dashboard; 5 months historical data

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

The constitution file contains template placeholders and no specific gates are defined. Proceeding with standard best practices:

| Gate | Status | Notes |
|------|--------|-------|
| Code Style | PASS | Follow existing project patterns (ruff, type hints) |
| Testing | PASS | pytest for backend, pytest-qt for UI |
| Security | PASS | Existing PIN infrastructure with bcrypt hashing |
| Observability | PASS | Existing logging patterns in place |

## Project Structure

### Documentation (this feature)

```text
specs/002-budget-panel/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
└── tasks.md             # Phase 2 output (/speckit.tasks command)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/
│   │   ├── budget.py              # NEW: Budget category, monthly budget, electricity models
│   │   └── protected_view.py      # EXISTING: Already includes "budget" as valid view
│   ├── schemas/
│   │   └── budget.py              # NEW: Pydantic schemas for budget API
│   ├── api/routes/
│   │   └── budget.py              # NEW: Budget data API endpoints
│   └── services/
│       └── pin_service.py         # EXISTING: PIN verification (no changes needed)
└── tests/
    └── test_budget.py             # NEW: Budget API tests

ui/
├── src/
│   ├── components/
│   │   ├── budget_card.py         # NEW: Budget category card with progress bar
│   │   ├── progress_bar.py        # NEW: Themed progress bar component
│   │   ├── mini_chart.py          # NEW: Mini trend graph component
│   │   └── glass_card.py          # EXISTING: Reusable glass card component
│   ├── views/
│   │   ├── budget_view.py         # NEW: Main budget panel content view
│   │   └── protected_view.py      # EXISTING: PIN protection wrapper
│   └── services/
│       └── api_client.py          # EXISTING: Extend with budget API methods
└── tests/
    └── test_budget_view.py        # NEW: Budget view tests
```

**Structure Decision**: Using existing backend/ui split structure. The budget panel follows the same pattern as other protected views (notes_view uses ProtectedView wrapper). Budget is already a valid view name in `ProtectedViewConfig.VALID_VIEWS`.

## Complexity Tracking

No constitution violations to justify.

## Integration Points

### Existing Infrastructure to Leverage

1. **PIN Protection**: `ProtectedView` class wraps any content view with PIN entry
   - `PinDialog` for PIN entry UI
   - `PinService` for bcrypt verification
   - `/protected/{view_name}/verify` API endpoint
   - "budget" already in `VALID_VIEWS`

2. **UI Components**:
   - `BaseView` for view lifecycle and navigation
   - `GlassCard` for category cards
   - `ThemeManager` for consistent styling

3. **API Client**: `APIClient` class in UI already handles:
   - `verify_pin()` method
   - Error handling patterns

### New Components Required

1. **Backend Models**: `BudgetCategory`, `MonthlyBudget`, `ElectricityRecord`
2. **Backend API**: `/budget/summary`, `/budget/trends`, `/budget/electricity`
3. **UI Components**: `BudgetCard`, `ProgressBar`, `MiniChart`, `BudgetView`

## Lockout Policy Note

The spec requires lockout after 5 failed PIN attempts (5 minutes). The existing `PinDialog` and `PinService` don't implement lockout. This will need to be added:
- Track failed attempts per view in database or memory
- Return lockout status in `/protected/{view_name}/verify` response
- UI displays lockout message and remaining time

## Chart Rendering Approach

PySide6 has native QPainter-based drawing. Options for charts:
1. **QPainter custom drawing** - Lightweight, no dependencies
2. **PyQtGraph** - Feature-rich but adds dependency
3. **QChart** - Qt's charting module (part of PySide6)

Recommendation: Use QPainter for mini charts (simple bar/line), QChart for monthly overview if needed.
