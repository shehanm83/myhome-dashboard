"""Pydantic schemas for budget API.

Defines request and response models for the budget panel endpoints.
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class CategorySummary(BaseModel):
    """Summary of a budget category for the current month.

    Attributes:
        name: Internal category identifier (e.g., "grocery").
        display_name: User-facing category name (e.g., "Grocery").
        icon: Icon identifier for UI display.
        allocation: Monthly allocation in SEK.
        spent: Amount spent this month in SEK.
        history: Historical spending for last N months (oldest to newest).
    """

    name: str = Field(..., description="Internal category identifier")
    display_name: str = Field(..., description="User-facing category name")
    icon: str = Field(..., description="Icon identifier")
    allocation: Decimal = Field(..., description="Monthly allocation in SEK")
    spent: Decimal = Field(..., description="Amount spent this month in SEK")
    history: list[Decimal] = Field(
        default_factory=list,
        description="Historical spending for last N months (oldest to newest)",
    )

    model_config = {"from_attributes": True}


class ElectricityHistoryItem(BaseModel):
    """Single electricity bill history entry.

    Attributes:
        month: Bill month in YYYY-MM format.
        amount: Bill amount in SEK.
        usage_kwh: Optional energy usage in kWh.
    """

    month: str = Field(..., description="Bill month in YYYY-MM format")
    amount: Decimal = Field(..., description="Bill amount in SEK")
    usage_kwh: Optional[Decimal] = Field(
        None, description="Energy usage in kWh (if available)"
    )


class ElectricitySummary(BaseModel):
    """Summary of electricity bills.

    Attributes:
        latest_bill: Most recent electricity bill in SEK.
        latest_month: Month of latest bill in YYYY-MM format.
        history: Historical electricity bills (oldest to newest).
    """

    latest_bill: Decimal = Field(..., description="Most recent electricity bill in SEK")
    latest_month: Optional[str] = Field(
        None, description="Month of latest bill in YYYY-MM format"
    )
    history: list[ElectricityHistoryItem] = Field(
        default_factory=list,
        description="Historical electricity bills (oldest to newest)",
    )


class MonthlyTotal(BaseModel):
    """Monthly spending totals across all categories.

    Attributes:
        month: Month in YYYY-MM format.
        grocery: Grocery spending.
        entertainment: Entertainment spending.
        eat_out: Eat out spending.
        total: Total spending across all categories.
    """

    month: str = Field(..., description="Month in YYYY-MM format")
    grocery: Decimal = Field(..., description="Grocery spending")
    entertainment: Decimal = Field(..., description="Entertainment spending")
    eat_out: Decimal = Field(..., description="Eat out spending")
    total: Decimal = Field(..., description="Total spending across all categories")


class BudgetSummaryResponse(BaseModel):
    """Complete budget summary response.

    Contains all data needed to render the budget panel.

    Attributes:
        current_month: Current month in YYYY-MM format.
        last_updated: Timestamp of last data update.
        categories: List of category summaries.
        electricity: Electricity bill summary.
        monthly_totals: Monthly totals for the overview chart.
    """

    current_month: str = Field(..., description="Current month in YYYY-MM format")
    last_updated: datetime = Field(..., description="Timestamp of last data update")
    categories: list[CategorySummary] = Field(
        ..., description="List of category summaries"
    )
    electricity: ElectricitySummary = Field(..., description="Electricity bill summary")
    monthly_totals: list[MonthlyTotal] = Field(
        ..., description="Monthly totals for the overview chart"
    )


class BudgetCategoryResponse(BaseModel):
    """Budget category response.

    Attributes:
        id: Unique identifier.
        name: Internal name.
        display_name: User-facing name.
        icon: Icon identifier.
        sort_order: Display order.
    """

    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Internal name")
    display_name: str = Field(..., description="User-facing name")
    icon: str = Field(..., description="Icon identifier")
    sort_order: int = Field(..., description="Display order")

    model_config = {"from_attributes": True}
