# Data Model: Budget Panel

**Feature**: 002-budget-panel
**Date**: 2025-12-29

## Overview

This document defines the data model for the budget panel feature, including database entities, relationships, and validation rules.

---

## Entity Relationship Diagram

```
┌─────────────────────┐     ┌─────────────────────────┐
│   BudgetCategory    │     │   MonthlyAllocation     │
├─────────────────────┤     ├─────────────────────────┤
│ id (UUID, PK)       │────<│ id (UUID, PK)           │
│ name (str, unique)  │     │ category_id (FK)        │
│ display_name (str)  │     │ year (int)              │
│ icon (str)          │     │ month (int)             │
│ sort_order (int)    │     │ allocation_amount (dec) │
│ created_at          │     │ created_at              │
│ updated_at          │     │ updated_at              │
└─────────────────────┘     └─────────────────────────┘
                                       │
                                       │
┌─────────────────────┐     ┌──────────┴──────────────┐
│  ElectricityBill    │     │      Transaction        │
├─────────────────────┤     ├─────────────────────────┤
│ id (UUID, PK)       │     │ id (UUID, PK)           │
│ year (int)          │     │ category_id (FK)        │
│ month (int)         │     │ amount (decimal)        │
│ amount (decimal)    │     │ description (str, opt)  │
│ usage_kwh (dec,opt) │     │ transaction_date (date) │
│ created_at          │     │ created_at              │
│ updated_at          │     │ updated_at              │
└─────────────────────┘     └─────────────────────────┘

┌─────────────────────────────┐
│   ProtectedViewConfig       │
├─────────────────────────────┤
│ id (UUID, PK)               │
│ view_name (str, unique)     │
│ pin_hash (str)              │
│ failed_attempts (int)       │  ← NEW field
│ locked_until (datetime,opt) │  ← NEW field
│ created_at                  │
│ updated_at                  │
└─────────────────────────────┘
```

---

## Entity Definitions

### 1. BudgetCategory

Defines the fixed budget categories tracked by the dashboard.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto | Unique identifier |
| name | String(50) | Unique, not null, indexed | Internal name (e.g., "grocery") |
| display_name | String(100) | Not null | User-facing name (e.g., "Grocery") |
| icon | String(50) | Not null | Icon identifier (e.g., "cart", "film", "utensils") |
| sort_order | Integer | Not null, default 0 | Display order in UI |
| created_at | DateTime | Not null, auto | Creation timestamp |
| updated_at | DateTime | Not null, auto-update | Last modification timestamp |

**Seed Data** (fixed 3 categories):
```python
[
    {"name": "grocery", "display_name": "Grocery", "icon": "cart", "sort_order": 1},
    {"name": "entertainment", "display_name": "Entertainment", "icon": "film", "sort_order": 2},
    {"name": "eat_out", "display_name": "Eat Out", "icon": "utensils", "sort_order": 3},
]
```

---

### 2. MonthlyAllocation

Monthly budget allocation for each category.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto | Unique identifier |
| category_id | UUID | FK → BudgetCategory.id, not null | Reference to category |
| year | Integer | Not null | Budget year (e.g., 2025) |
| month | Integer | Not null, 1-12 | Budget month |
| allocation_amount | Decimal(10,2) | Not null, >= 0 | Allocated budget in SEK |
| created_at | DateTime | Not null, auto | Creation timestamp |
| updated_at | DateTime | Not null, auto-update | Last modification timestamp |

**Constraints**:
- Unique index on (category_id, year, month)
- Allocation amount must be >= 0

**Behavior**:
- If no allocation exists for current month, inherit from previous month
- If no previous month exists, use 0

---

### 3. Transaction

Individual spending transactions (entered via mobile app).

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto | Unique identifier |
| category_id | UUID | FK → BudgetCategory.id, not null | Spending category |
| amount | Decimal(10,2) | Not null, > 0 | Transaction amount in SEK |
| description | String(255) | Optional | Transaction description |
| transaction_date | Date | Not null | Date of transaction |
| created_at | DateTime | Not null, auto | Creation timestamp |
| updated_at | DateTime | Not null, auto-update | Last modification timestamp |

**Constraints**:
- Amount must be positive
- Index on (category_id, transaction_date) for efficient monthly aggregation

---

### 4. ElectricityBill

Monthly electricity bill records.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto | Unique identifier |
| year | Integer | Not null | Bill year |
| month | Integer | Not null, 1-12 | Bill month |
| amount | Decimal(10,2) | Not null, >= 0 | Bill amount in SEK |
| usage_kwh | Decimal(10,2) | Optional | Energy usage in kWh |
| created_at | DateTime | Not null, auto | Creation timestamp |
| updated_at | DateTime | Not null, auto-update | Last modification timestamp |

**Constraints**:
- Unique index on (year, month)
- Amount must be >= 0

---

### 5. ProtectedViewConfig (Extended)

Existing model with new fields for lockout tracking.

| Field | Type | Constraints | Description |
|-------|------|-------------|-------------|
| id | UUID | PK, auto | Existing |
| view_name | String(50) | Unique, not null | Existing |
| pin_hash | String(128) | Not null | Existing |
| **failed_attempts** | Integer | Not null, default 0 | **NEW**: Count of consecutive failed PIN attempts |
| **locked_until** | DateTime | Optional, nullable | **NEW**: Timestamp when lockout expires |
| created_at | DateTime | Not null | Existing |
| updated_at | DateTime | Not null | Existing |

**Lockout Logic**:
- After 5 consecutive failed attempts: set `locked_until = now + 5 minutes`
- On successful verification: reset `failed_attempts = 0`, `locked_until = null`
- On verification request: check if `locked_until > now` → reject with lockout info

---

## Aggregation Queries

### Monthly Spending by Category

```sql
SELECT
    bc.name,
    bc.display_name,
    COALESCE(SUM(t.amount), 0) as spent
FROM budget_categories bc
LEFT JOIN transactions t ON t.category_id = bc.id
    AND YEAR(t.transaction_date) = :year
    AND MONTH(t.transaction_date) = :month
GROUP BY bc.id
ORDER BY bc.sort_order;
```

### Historical Spending (Last N Months)

```sql
SELECT
    YEAR(t.transaction_date) as year,
    MONTH(t.transaction_date) as month,
    bc.name as category,
    COALESCE(SUM(t.amount), 0) as spent
FROM budget_categories bc
CROSS JOIN (
    SELECT DISTINCT YEAR(transaction_date) as y, MONTH(transaction_date) as m
    FROM transactions
    ORDER BY y DESC, m DESC
    LIMIT :n_months
) months
LEFT JOIN transactions t ON t.category_id = bc.id
    AND YEAR(t.transaction_date) = months.y
    AND MONTH(t.transaction_date) = months.m
GROUP BY months.y, months.m, bc.id
ORDER BY months.y, months.m, bc.sort_order;
```

---

## State Transitions

### PIN Verification State Machine

```
                    ┌──────────────────┐
                    │     UNLOCKED     │
                    │ (attempts = 0)   │
                    └────────┬─────────┘
                             │ wrong PIN
                             ▼
                    ┌──────────────────┐
            ┌──────>│   ATTEMPT 1-4    │<─────┐
            │       └────────┬─────────┘      │
            │                │ wrong PIN      │
            │                ▼                │
            │       ┌──────────────────┐      │
            │       │    ATTEMPT 5     │      │
            │       └────────┬─────────┘      │
            │                │                │
correct PIN │                ▼                │ correct PIN
            │       ┌──────────────────┐      │
            │       │     LOCKED       │      │
            │       │ (5 min timeout)  │──────┘
            │       └────────┬─────────┘    (after timeout)
            │                │
            └────────────────┘
```

---

## Validation Rules

### BudgetCategory
- `name`: lowercase, alphanumeric with underscores, 1-50 chars
- `display_name`: 1-100 chars
- `icon`: valid icon identifier from allowed set

### MonthlyAllocation
- `year`: 2020-2100
- `month`: 1-12
- `allocation_amount`: 0 to 999,999.99

### Transaction
- `amount`: 0.01 to 999,999.99
- `transaction_date`: not in future (max: today)
- `description`: max 255 chars (optional)

### ElectricityBill
- `year`: 2020-2100
- `month`: 1-12
- `amount`: 0 to 999,999.99
- `usage_kwh`: 0 to 99,999.99 (optional)

---

## Database Migration Notes

1. Create new tables: `budget_categories`, `monthly_allocations`, `transactions`, `electricity_bills`
2. Alter `protected_view_configs`: add `failed_attempts`, `locked_until` columns
3. Seed `budget_categories` with 3 fixed categories
4. Add indexes for common query patterns
