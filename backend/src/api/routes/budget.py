"""Budget panel API routes.

Endpoints for retrieving budget data for the budget panel display.
"""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from src.database import get_db
from src.schemas.budget import (
    BudgetCategoryResponse,
    BudgetSummaryResponse,
    CategorySummary,
    ElectricityHistoryItem,
    ElectricitySummary,
    MonthlyTotal,
)
from src.services.budget_service import get_budget_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/budget", tags=["Budget"])


@router.get(
    "/summary",
    response_model=BudgetSummaryResponse,
    summary="Get budget summary",
    description="Returns complete budget summary including current month allocations, "
    "spending, historical trends, electricity bills, and monthly totals.",
)
async def get_budget_summary(
    months: Annotated[
        int,
        Query(
            ge=1,
            le=12,
            description="Number of months of history to include",
        ),
    ] = 5,
    db: Session = Depends(get_db),
) -> BudgetSummaryResponse:
    """Get budget summary for the budget panel.

    Args:
        months: Number of months of history to include (1-12, default 5).
        db: Database session.

    Returns:
        BudgetSummaryResponse with all budget data.
    """
    service = get_budget_service(db)
    summary = service.get_budget_summary(months=months)

    # Convert to response models
    categories = [
        CategorySummary(
            name=cat["name"],
            display_name=cat["display_name"],
            icon=cat["icon"],
            allocation=cat["allocation"],
            spent=cat["spent"],
            history=cat["history"],
        )
        for cat in summary["categories"]
    ]

    electricity = ElectricitySummary(
        latest_bill=summary["electricity"]["latest_bill"],
        latest_month=summary["electricity"]["latest_month"],
        history=[
            ElectricityHistoryItem(
                month=item["month"],
                amount=item["amount"],
                usage_kwh=item["usage_kwh"],
            )
            for item in summary["electricity"]["history"]
        ],
    )

    monthly_totals = [
        MonthlyTotal(
            month=total["month"],
            grocery=total["grocery"],
            entertainment=total["entertainment"],
            eat_out=total["eat_out"],
            total=total["total"],
        )
        for total in summary["monthly_totals"]
    ]

    return BudgetSummaryResponse(
        current_month=summary["current_month"],
        last_updated=summary["last_updated"],
        categories=categories,
        electricity=electricity,
        monthly_totals=monthly_totals,
    )


@router.get(
    "/categories",
    response_model=list[BudgetCategoryResponse],
    summary="Get budget categories",
    description="Returns all configured budget categories.",
)
async def get_budget_categories(
    db: Session = Depends(get_db),
) -> list[BudgetCategoryResponse]:
    """Get all budget categories.

    Args:
        db: Database session.

    Returns:
        List of BudgetCategoryResponse models.
    """
    service = get_budget_service(db)
    categories = service.get_categories()

    return [
        BudgetCategoryResponse(
            id=cat.id,
            name=cat.name,
            display_name=cat.display_name,
            icon=cat.icon,
            sort_order=cat.sort_order,
        )
        for cat in categories
    ]
