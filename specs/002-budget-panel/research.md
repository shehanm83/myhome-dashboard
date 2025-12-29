# Research: Budget Panel with PIN Protection

**Feature**: 002-budget-panel
**Date**: 2025-12-29

## Research Summary

This document consolidates research findings for implementing the budget panel feature.

---

## 1. Chart Rendering in PySide6

### Decision: QPainter for mini charts, QChartView for monthly overview

### Rationale
- **Mini trend charts**: Simple 5-bar sparklines don't need a full charting library. QPainter provides lightweight, custom drawing with full control over appearance.
- **Monthly overview**: QChartView (part of PySide6.QtCharts) provides stacked bar charts with minimal code and good performance.
- **No external dependencies**: Both solutions are part of PySide6, avoiding new dependencies.

### Alternatives Considered

| Option | Pros | Cons | Decision |
|--------|------|------|----------|
| QPainter only | No dependencies, full control, lightweight | More code for complex charts | Use for mini charts |
| QChartView | Built-in to PySide6, feature-rich | Heavier for simple sparklines | Use for monthly overview |
| PyQtGraph | Very powerful, scientific plotting | Adds dependency, overkill for dashboard | Rejected |
| Matplotlib + Qt backend | Full-featured | Heavy dependency, slower rendering | Rejected |

### Implementation Notes
```python
# Mini chart with QPainter (sparkline)
def paintEvent(self, event):
    painter = QPainter(self)
    # Draw simple bars for each month
    for i, value in enumerate(self._data):
        bar_height = (value / max_value) * self.height()
        painter.fillRect(x, y, bar_width, bar_height, color)
```

---

## 2. PIN Lockout Implementation

### Decision: Database-backed lockout with timestamp tracking

### Rationale
- Persists across application restarts
- Consistent with existing `ProtectedViewConfig` model pattern
- Server-side enforcement prevents client bypass

### Alternatives Considered

| Option | Pros | Cons | Decision |
|--------|------|------|----------|
| Database tracking | Persists, server-enforced | Slightly more complex | **Selected** |
| In-memory (backend) | Simple | Lost on restart | Rejected |
| Client-side only | Very simple | Easily bypassed | Rejected |
| Redis/cache | Fast, distributed | Overkill for single dashboard | Rejected |

### Implementation Approach
1. Add fields to `ProtectedViewConfig` model:
   - `failed_attempts: int` (default 0)
   - `locked_until: datetime | None` (null = not locked)
2. Update `/protected/{view_name}/verify` endpoint:
   - Check lockout before verifying PIN
   - Increment failed attempts on wrong PIN
   - Set `locked_until` after 5 failures
   - Reset on successful verification
3. Return lockout info in response for UI display

---

## 3. Progress Bar Component Design

### Decision: Custom themed widget inheriting from QProgressBar

### Rationale
- PySide6's QProgressBar is customizable via stylesheets
- Needs theme integration with existing `ThemeManager`
- Overspending indicator requires custom rendering (>100%)

### Implementation Notes
- Subclass QProgressBar for full style control
- Support value > maximum for overspending visualization
- Color transitions: green (0-70%), yellow (70-90%), red (90%+), purple (>100%)

```python
class ThemedProgressBar(QProgressBar):
    def __init__(self):
        super().__init__()
        self.setTextVisible(True)
        self._update_style()

    def _get_color_for_percentage(self, pct: float) -> str:
        if pct > 100:
            return "#9c27b0"  # Purple for overspent
        elif pct > 90:
            return "#f44336"  # Red
        elif pct > 70:
            return "#ff9800"  # Orange/Yellow
        return "#4caf50"  # Green
```

---

## 4. Budget Data API Structure

### Decision: Single endpoint returning all budget data for current month

### Rationale
- Reduces API calls (1 request vs. multiple)
- Budget panel loads all data at once after PIN entry
- Simpler client-side logic

### Alternatives Considered

| Option | Pros | Cons | Decision |
|--------|------|------|----------|
| Single composite endpoint | Fewer requests, atomic | Larger payload | **Selected** |
| Separate endpoints per section | Fine-grained caching | More requests, complex client | Rejected |
| GraphQL | Flexible queries | Overkill, new dependency | Rejected |

### API Design

```
GET /budget/summary?months=5
Response: {
    "current_month": "2025-12",
    "last_updated": "2025-12-29T21:45:00Z",
    "categories": [
        {
            "name": "grocery",
            "display_name": "Grocery",
            "icon": "cart",
            "allocation": 6000,
            "spent": 4200,
            "history": [3800, 4100, 5200, 4500, 4200]  // last 5 months
        },
        ...
    ],
    "electricity": {
        "latest_bill": 1250,
        "history": [1100, 1300, 1150, 1400, 1250]
    },
    "monthly_totals": [
        {"month": "2025-08", "grocery": 3800, "entertainment": 1100, "eat_out": 2500},
        ...
    ]
}
```

---

## 5. Data Model Alignment with Mobile App

### Decision: Backend stores transactions; aggregation computed on read

### Rationale
- Mobile app (`mobile/budget-app`) enters individual transactions
- Dashboard needs only aggregated views
- Keeps flexibility for future features (transaction details, filters)

### Data Flow
```
Mobile App → POST /transactions → Backend DB
                                      ↓
Dashboard UI → GET /budget/summary → Backend aggregates → Response
```

### Key Entities (backend)
1. **BudgetCategory**: Static definition (name, icon, default allocation)
2. **MonthlyAllocation**: Per-category allocation for each month
3. **Transaction**: Individual spending records
4. **ElectricityBill**: Monthly electricity costs

---

## 6. Currency Formatting

### Decision: Server-side formatting with SEK locale

### Rationale
- Consistent formatting across all clients
- Backend knows the configured currency
- Simpler UI implementation

### Format Examples
- `4,200 SEK` (amounts)
- `4,200 / 6,000` (progress display)

### Implementation
```python
def format_sek(amount: float) -> str:
    return f"{amount:,.0f}".replace(",", " ") + " SEK"
```

---

## 7. Existing Code Patterns to Follow

### Backend Patterns
- Models: Use `Base`, `UUIDMixin`, `TimestampMixin` from `src/models/base.py`
- Schemas: Pydantic models in `src/schemas/` with `Response` suffix
- Routes: APIRouter with prefix, tags, OpenAPI descriptions
- Logging: Use module-level logger from `logging_config.py`

### UI Patterns
- Views: Inherit from `BaseView`, implement `on_activated()` / `on_deactivated()`
- Components: Use `GlassCard` for cards, `ThemeManager` for colors
- Protected views: Use `ProtectedView` wrapper (already supports "budget")
- API calls: Use `APIClient` class, extend with new methods

---

## 8. Missing Infrastructure

### Items to Implement

1. **PIN Lockout System** (FR-002)
   - Extend `ProtectedViewConfig` model
   - Update verify endpoint
   - Add lockout UI state

2. **Budget Models** (new)
   - `BudgetCategory`
   - `MonthlyAllocation`
   - `Transaction`
   - `ElectricityBill`

3. **Chart Components** (new)
   - `MiniSparkline` for category trends
   - `StackedBarChart` for monthly overview

4. **Budget View Integration**
   - Register "budget" view in main app
   - Add navigation entry

---

## Conclusion

All technical decisions have been made. No NEEDS CLARIFICATION items remain. Ready to proceed to Phase 1 (data-model.md, contracts/, quickstart.md).
