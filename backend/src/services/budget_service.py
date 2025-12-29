"""Budget service for aggregating budget data.

Provides business logic for computing budget summaries,
category spending, and historical trends.
"""

import logging
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from src.models.budget import (
    BudgetCategory,
    ElectricityBill,
    MonthlyAllocation,
    Transaction,
)

logger = logging.getLogger(__name__)


class BudgetService:
    """Service for budget data aggregation and summary computation.

    Provides methods to:
    - Get category spending for current month
    - Get historical spending trends
    - Get electricity bill summaries
    - Compute monthly totals across categories
    """

    def __init__(self, db: Session) -> None:
        """Initialize the budget service.

        Args:
            db: Database session.
        """
        self.db = db

    def get_categories(self) -> list[BudgetCategory]:
        """Get all budget categories ordered by sort_order.

        Returns:
            List of BudgetCategory models.
        """
        return (
            self.db.query(BudgetCategory)
            .order_by(BudgetCategory.sort_order)
            .all()
        )

    def get_category_allocation(
        self,
        category_id: str,
        year: int,
        month: int,
    ) -> Decimal:
        """Get the allocation amount for a category in a specific month.

        Args:
            category_id: UUID of the category.
            year: Budget year.
            month: Budget month (1-12).

        Returns:
            Allocation amount, or Decimal("0.00") if not found.
        """
        allocation = (
            self.db.query(MonthlyAllocation)
            .filter(
                MonthlyAllocation.category_id == category_id,
                MonthlyAllocation.year == year,
                MonthlyAllocation.month == month,
            )
            .first()
        )
        return allocation.allocation_amount if allocation else Decimal("0.00")

    def get_category_spending(
        self,
        category_id: str,
        year: int,
        month: int,
    ) -> Decimal:
        """Get total spending for a category in a specific month.

        Args:
            category_id: UUID of the category.
            year: Budget year.
            month: Budget month (1-12).

        Returns:
            Total spending amount.
        """
        # Calculate start and end dates for the month
        start_date = date(year, month, 1)
        if month == 12:
            end_date = date(year + 1, 1, 1)
        else:
            end_date = date(year, month + 1, 1)

        result = (
            self.db.query(func.sum(Transaction.amount))
            .filter(
                Transaction.category_id == category_id,
                Transaction.transaction_date >= start_date,
                Transaction.transaction_date < end_date,
            )
            .scalar()
        )
        return result or Decimal("0.00")

    def get_category_spending_history(
        self,
        category_id: str,
        months: int = 5,
        reference_date: Optional[date] = None,
    ) -> list[Decimal]:
        """Get historical spending for a category over past months.

        Args:
            category_id: UUID of the category.
            months: Number of months of history to include.
            reference_date: Reference date (defaults to today).

        Returns:
            List of spending amounts, oldest to newest.
        """
        if reference_date is None:
            reference_date = date.today()

        history = []
        for i in range(months - 1, -1, -1):
            # Calculate the month offset
            year = reference_date.year
            month = reference_date.month - i
            while month <= 0:
                month += 12
                year -= 1

            spending = self.get_category_spending(category_id, year, month)
            history.append(spending)

        return history

    def get_electricity_history(
        self,
        months: int = 5,
    ) -> list[ElectricityBill]:
        """Get electricity bill history.

        Args:
            months: Maximum number of months to return.

        Returns:
            List of ElectricityBill models, oldest to newest.
        """
        return (
            self.db.query(ElectricityBill)
            .order_by(
                ElectricityBill.year.desc(),
                ElectricityBill.month.desc(),
            )
            .limit(months)
            .all()[::-1]  # Reverse to get oldest first
        )

    def get_latest_electricity_bill(self) -> Optional[ElectricityBill]:
        """Get the most recent electricity bill.

        Returns:
            Latest ElectricityBill or None if no bills exist.
        """
        return (
            self.db.query(ElectricityBill)
            .order_by(
                ElectricityBill.year.desc(),
                ElectricityBill.month.desc(),
            )
            .first()
        )

    def get_monthly_totals(
        self,
        months: int = 5,
        reference_date: Optional[date] = None,
    ) -> list[dict]:
        """Get monthly spending totals across all categories.

        Args:
            months: Number of months to include.
            reference_date: Reference date (defaults to today).

        Returns:
            List of dicts with month, category totals, and grand total.
        """
        if reference_date is None:
            reference_date = date.today()

        categories = self.get_categories()
        totals = []

        for i in range(months - 1, -1, -1):
            # Calculate the month offset
            year = reference_date.year
            month = reference_date.month - i
            while month <= 0:
                month += 12
                year -= 1

            month_data = {
                "month": f"{year}-{month:02d}",
                "grocery": Decimal("0.00"),
                "entertainment": Decimal("0.00"),
                "eat_out": Decimal("0.00"),
                "total": Decimal("0.00"),
            }

            for category in categories:
                spending = self.get_category_spending(category.id, year, month)
                month_data[category.name] = spending
                month_data["total"] += spending

            totals.append(month_data)

        return totals

    def get_last_transaction_time(self) -> Optional[datetime]:
        """Get the timestamp of the most recent transaction.

        Returns:
            Datetime of last transaction update, or None if no transactions.
        """
        result = (
            self.db.query(func.max(Transaction.updated_at))
            .scalar()
        )
        return result

    def get_budget_summary(
        self,
        months: int = 5,
    ) -> dict:
        """Get complete budget summary for the budget panel.

        Args:
            months: Number of months of history to include.

        Returns:
            Dict containing all budget summary data.
        """
        today = date.today()
        current_month = f"{today.year}-{today.month:02d}"

        # Get categories with their current month data and history
        categories = []
        for category in self.get_categories():
            allocation = self.get_category_allocation(
                category.id, today.year, today.month
            )
            spent = self.get_category_spending(
                category.id, today.year, today.month
            )
            history = self.get_category_spending_history(category.id, months)

            categories.append({
                "name": category.name,
                "display_name": category.display_name,
                "icon": category.icon,
                "allocation": allocation,
                "spent": spent,
                "history": history,
            })

        # Get electricity data
        latest_bill = self.get_latest_electricity_bill()
        electricity_history = self.get_electricity_history(months)

        electricity = {
            "latest_bill": latest_bill.amount if latest_bill else Decimal("0.00"),
            "latest_month": (
                f"{latest_bill.year}-{latest_bill.month:02d}" if latest_bill else None
            ),
            "history": [
                {
                    "month": f"{bill.year}-{bill.month:02d}",
                    "amount": bill.amount,
                    "usage_kwh": bill.usage_kwh,
                }
                for bill in electricity_history
            ],
        }

        # Get monthly totals
        monthly_totals = self.get_monthly_totals(months)

        # Determine last updated time
        last_tx_time = self.get_last_transaction_time()
        last_updated = last_tx_time or datetime.now(timezone.utc)

        return {
            "current_month": current_month,
            "last_updated": last_updated,
            "categories": categories,
            "electricity": electricity,
            "monthly_totals": monthly_totals,
        }


# Singleton instance cache
_budget_service: Optional[BudgetService] = None


def get_budget_service(db: Session) -> BudgetService:
    """Get a BudgetService instance.

    Args:
        db: Database session.

    Returns:
        BudgetService instance.
    """
    return BudgetService(db)
