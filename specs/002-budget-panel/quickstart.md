# Quickstart: Budget Panel Implementation

**Feature**: 002-budget-panel
**Date**: 2025-12-29

## Overview

This guide provides step-by-step instructions for implementing the budget panel feature.

---

## Prerequisites

- Python 3.11+ installed
- Backend virtual environment activated (`backend/venv`)
- UI dependencies installed
- Database initialized

```bash
# Backend setup
cd backend
source venv/bin/activate
pip install -r requirements.txt

# UI setup
cd ../ui
pip install -r requirements.txt
```

---

## Implementation Order

### Phase 1: Backend Data Layer

1. **Database Models** (`backend/src/models/budget.py`)
   ```python
   from src.models.base import Base, UUIDMixin, TimestampMixin

   class BudgetCategory(Base, UUIDMixin, TimestampMixin):
       __tablename__ = "budget_categories"
       # name, display_name, icon, sort_order

   class MonthlyAllocation(Base, UUIDMixin, TimestampMixin):
       __tablename__ = "monthly_allocations"
       # category_id, year, month, allocation_amount

   class Transaction(Base, UUIDMixin, TimestampMixin):
       __tablename__ = "transactions"
       # category_id, amount, description, transaction_date

   class ElectricityBill(Base, UUIDMixin, TimestampMixin):
       __tablename__ = "electricity_bills"
       # year, month, amount, usage_kwh
   ```

2. **Extend ProtectedViewConfig** (`backend/src/models/protected_view.py`)
   ```python
   # Add new fields
   failed_attempts: Mapped[int] = mapped_column(default=0)
   locked_until: Mapped[datetime | None] = mapped_column(nullable=True)
   ```

3. **Run migrations**
   ```bash
   # Create migration (if using Alembic) or run init_db
   cd backend
   python -m src.models.init_db
   ```

### Phase 2: Backend API

4. **Pydantic Schemas** (`backend/src/schemas/budget.py`)
   ```python
   from pydantic import BaseModel

   class CategorySummary(BaseModel):
       name: str
       display_name: str
       icon: str
       allocation: float
       spent: float
       history: list[float]

   class BudgetSummaryResponse(BaseModel):
       current_month: str
       last_updated: datetime
       categories: list[CategorySummary]
       electricity: ElectricitySummary
       monthly_totals: list[MonthlyTotal]
   ```

5. **API Routes** (`backend/src/api/routes/budget.py`)
   ```python
   from fastapi import APIRouter, Depends

   router = APIRouter(prefix="/budget", tags=["Budget"])

   @router.get("/summary", response_model=BudgetSummaryResponse)
   async def get_budget_summary(months: int = 5, db: Session = Depends(get_db)):
       # Aggregate and return budget data
       pass
   ```

6. **Update PIN Verification** (`backend/src/api/routes/protected.py`)
   - Add lockout check before PIN verification
   - Track failed attempts
   - Return 429 with LockoutResponse when locked

7. **Register Routes** (`backend/src/api/__init__.py`)
   ```python
   from src.api.routes.budget import router as budget_router
   app.include_router(budget_router)
   ```

### Phase 3: UI Components

8. **Progress Bar Component** (`ui/src/components/progress_bar.py`)
   ```python
   from PySide6.QtWidgets import QProgressBar
   from src.theme import ThemeManager

   class ThemedProgressBar(QProgressBar):
       def __init__(self, parent=None):
           super().__init__(parent)
           self._update_style()

       def _get_color_for_percentage(self, pct: float) -> str:
           if pct > 100: return "#9c27b0"  # Purple (overspent)
           if pct > 90: return "#f44336"   # Red
           if pct > 70: return "#ff9800"   # Orange
           return "#4caf50"                 # Green
   ```

9. **Mini Chart Component** (`ui/src/components/mini_chart.py`)
   ```python
   from PySide6.QtWidgets import QWidget
   from PySide6.QtGui import QPainter, QColor

   class MiniSparkline(QWidget):
       def __init__(self, parent=None):
           super().__init__(parent)
           self._data = []

       def set_data(self, values: list[float]):
           self._data = values
           self.update()

       def paintEvent(self, event):
           # Draw bar chart with QPainter
           pass
   ```

10. **Budget Card Component** (`ui/src/components/budget_card.py`)
    ```python
    from src.components.glass_card import GlassCard
    from src.components.progress_bar import ThemedProgressBar
    from src.components.mini_chart import MiniSparkline

    class BudgetCard(GlassCard):
        def __init__(self, category_name: str, parent=None):
            super().__init__(parent)
            self._setup_ui()

        def update_data(self, allocation: float, spent: float, history: list[float]):
            # Update progress bar and chart
            pass
    ```

### Phase 4: UI View Integration

11. **Budget View** (`ui/src/views/budget_view.py`)
    ```python
    from src.views.base_view import BaseView
    from src.components.budget_card import BudgetCard

    class BudgetView(BaseView):
        SHOW_NAV_BAR = True

        def __init__(self, parent=None):
            super().__init__(parent)
            self._setup_ui()

        def on_activated(self):
            self._fetch_budget_data()

        def _fetch_budget_data(self):
            # Call API client to get budget summary
            pass
    ```

12. **Extend API Client** (`ui/src/services/api_client.py`)
    ```python
    def get_budget_summary(self, months: int = 5) -> dict:
        response = self._session.get(f"{self._base_url}/budget/summary?months={months}")
        response.raise_for_status()
        return response.json()
    ```

13. **Register Budget View in Main App**
    ```python
    # Create protected budget view
    budget_view = ProtectedView(
        view_name="budget",
        display_name="Budget",
        content_view_class=BudgetView,
        api_client=api_client,
    )

    # Add to navigation
    nav_bar.add_view("budget", "Budget", "wallet")
    ```

---

## Testing

### Backend Tests

```bash
cd backend
pytest tests/test_budget.py -v
```

Key test cases:
- Budget summary returns correct data structure
- PIN lockout triggers after 5 failed attempts
- Lockout expires after 5 minutes
- Successful PIN resets failed attempt counter

### UI Tests

```bash
cd ui
pytest tests/test_budget_view.py -v
```

Key test cases:
- BudgetCard displays correct values
- Progress bar colors change at thresholds
- MiniSparkline renders data correctly
- BudgetView fetches and displays data

---

## Verification Checklist

- [ ] Database tables created successfully
- [ ] Seed data inserted for 3 categories
- [ ] `/budget/summary` returns correct JSON structure
- [ ] PIN lockout works (5 attempts, 5 minute timeout)
- [ ] Budget cards render with progress bars
- [ ] Mini trend charts display historical data
- [ ] Monthly overview chart renders
- [ ] Overspending indicator (>100%) displays correctly
- [ ] PIN entry required every time panel accessed
- [ ] Navigation to/from budget panel works

---

## Common Issues

### Issue: "No module named 'src.models.budget'"
**Solution**: Ensure `__init__.py` imports the new model.

### Issue: Charts not rendering
**Solution**: Ensure `paintEvent` calls `update()` after data changes.

### Issue: PIN lockout not persisting
**Solution**: Verify database migration added `failed_attempts` and `locked_until` columns.

---

## Files to Create

| File | Description |
|------|-------------|
| `backend/src/models/budget.py` | Database models |
| `backend/src/schemas/budget.py` | Pydantic schemas |
| `backend/src/api/routes/budget.py` | API endpoints |
| `backend/tests/test_budget.py` | Backend tests |
| `ui/src/components/progress_bar.py` | Themed progress bar |
| `ui/src/components/mini_chart.py` | Sparkline chart |
| `ui/src/components/budget_card.py` | Category card |
| `ui/src/views/budget_view.py` | Main budget panel |
| `ui/tests/test_budget_view.py` | UI tests |

## Files to Modify

| File | Changes |
|------|---------|
| `backend/src/models/protected_view.py` | Add lockout fields |
| `backend/src/models/__init__.py` | Export new models |
| `backend/src/api/routes/protected.py` | Add lockout logic |
| `backend/src/api/__init__.py` | Register budget router |
| `ui/src/services/api_client.py` | Add budget API methods |
| `ui/src/main.py` | Register budget view |
