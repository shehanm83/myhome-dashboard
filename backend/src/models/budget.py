"""Budget models for the budget panel feature.

Provides database models for budget categories, allocations, transactions,
and electricity bills.
"""

import logging
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Date, ForeignKey, Index, Integer, Numeric, String
from sqlalchemy.orm import Mapped, Session, mapped_column, relationship

from src.models.base import Base, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    pass

logger = logging.getLogger(__name__)


class BudgetCategory(Base, UUIDMixin, TimestampMixin):
    """Budget category definition.

    Represents a fixed budget category like Grocery, Entertainment, or Eat Out.
    Categories are seeded at initialization and not user-modifiable.

    Attributes:
        id: Unique identifier (UUID).
        name: Internal name (e.g., "grocery").
        display_name: User-facing name (e.g., "Grocery").
        icon: Icon identifier for UI display.
        sort_order: Display order in the UI.
        created_at: When the category was created.
        updated_at: When the category was last modified.
    """

    __tablename__ = "budget_categories"

    name: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )
    display_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    icon: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )
    sort_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    # Relationships
    allocations: Mapped[list["MonthlyAllocation"]] = relationship(
        back_populates="category",
        cascade="all, delete-orphan",
    )
    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="category",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<BudgetCategory(name={self.name!r}, display_name={self.display_name!r})>"


class MonthlyAllocation(Base, UUIDMixin, TimestampMixin):
    """Monthly budget allocation for a category.

    Stores the allocated budget amount for a specific category and month.

    Attributes:
        id: Unique identifier (UUID).
        category_id: Reference to the budget category.
        year: Budget year (e.g., 2025).
        month: Budget month (1-12).
        allocation_amount: Allocated budget in SEK.
        created_at: When the allocation was created.
        updated_at: When the allocation was last modified.
    """

    __tablename__ = "monthly_allocations"
    __table_args__ = (
        Index("ix_monthly_allocations_category_year_month", "category_id", "year", "month", unique=True),
    )

    category_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("budget_categories.id", ondelete="CASCADE"),
        nullable=False,
    )
    year: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    month: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    allocation_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        default=Decimal("0.00"),
    )

    # Relationships
    category: Mapped["BudgetCategory"] = relationship(back_populates="allocations")

    def __repr__(self) -> str:
        """String representation."""
        return f"<MonthlyAllocation(category_id={self.category_id!r}, {self.year}-{self.month:02d}, amount={self.allocation_amount})>"


class Transaction(Base, UUIDMixin, TimestampMixin):
    """Individual spending transaction.

    Records individual spending entries that contribute to category totals.
    Transactions are entered via the mobile app.

    Attributes:
        id: Unique identifier (UUID).
        category_id: Reference to the budget category.
        amount: Transaction amount in SEK.
        description: Optional transaction description.
        transaction_date: Date of the transaction.
        created_at: When the transaction was created.
        updated_at: When the transaction was last modified.
    """

    __tablename__ = "transactions"
    __table_args__ = (
        Index("ix_transactions_category_date", "category_id", "transaction_date"),
    )

    category_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("budget_categories.id", ondelete="CASCADE"),
        nullable=False,
    )
    amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )
    description: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
    )
    transaction_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    # Relationships
    category: Mapped["BudgetCategory"] = relationship(back_populates="transactions")

    def __repr__(self) -> str:
        """String representation."""
        return f"<Transaction(category_id={self.category_id!r}, amount={self.amount}, date={self.transaction_date})>"


class ElectricityBill(Base, UUIDMixin, TimestampMixin):
    """Monthly electricity bill record.

    Stores electricity bill amounts and optional usage data.

    Attributes:
        id: Unique identifier (UUID).
        year: Bill year.
        month: Bill month (1-12).
        amount: Bill amount in SEK.
        usage_kwh: Optional energy usage in kWh.
        created_at: When the record was created.
        updated_at: When the record was last modified.
    """

    __tablename__ = "electricity_bills"
    __table_args__ = (
        Index("ix_electricity_bills_year_month", "year", "month", unique=True),
    )

    year: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    month: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )
    amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
    )
    usage_kwh: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(10, 2),
        nullable=True,
    )

    def __repr__(self) -> str:
        """String representation."""
        return f"<ElectricityBill({self.year}-{self.month:02d}, amount={self.amount})>"


# Seed data for fixed budget categories
BUDGET_CATEGORY_SEED_DATA = [
    {"name": "grocery", "display_name": "Grocery", "icon": "cart", "sort_order": 1},
    {"name": "entertainment", "display_name": "Entertainment", "icon": "film", "sort_order": 2},
    {"name": "eat_out", "display_name": "Eat Out", "icon": "utensils", "sort_order": 3},
]


def seed_budget_categories(db: Session) -> list[BudgetCategory]:
    """Seed the database with fixed budget categories.

    Args:
        db: Database session.

    Returns:
        List of created or existing BudgetCategory instances.
    """
    categories = []

    for data in BUDGET_CATEGORY_SEED_DATA:
        # Check if category already exists
        existing = db.query(BudgetCategory).filter(BudgetCategory.name == data["name"]).first()

        if existing:
            logger.debug(f"Budget category already exists: {data['name']}")
            categories.append(existing)
        else:
            category = BudgetCategory(**data)
            db.add(category)
            logger.info(f"Created budget category: {data['name']}")
            categories.append(category)

    db.commit()
    return categories
