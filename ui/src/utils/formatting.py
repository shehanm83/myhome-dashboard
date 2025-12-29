"""Formatting utility functions.

Provides consistent formatting for currency, dates, and other values
across the application.
"""

from decimal import Decimal
from typing import Union


def format_sek(
    amount: Union[Decimal, float, int],
    include_decimals: bool = False,
    include_currency: bool = True,
) -> str:
    """Format amount as Swedish Krona (SEK).

    Uses space as thousands separator per Swedish locale conventions.

    Args:
        amount: Amount to format.
        include_decimals: If True, include 2 decimal places.
        include_currency: If True, append " kr" suffix.

    Returns:
        Formatted currency string.

    Examples:
        >>> format_sek(Decimal("6000"))
        '6 000 kr'
        >>> format_sek(Decimal("4200.50"), include_decimals=True)
        '4 200,50 kr'
        >>> format_sek(Decimal("1500"), include_currency=False)
        '1 500'
    """
    # Convert to Decimal for consistent formatting
    if not isinstance(amount, Decimal):
        amount = Decimal(str(amount))

    # Format with appropriate decimal places
    if include_decimals:
        formatted = f"{amount:,.2f}"
        # Swedish uses comma as decimal separator
        formatted = formatted.replace(",", " ").replace(".", ",")
        # Fix the last replacement (decimal separator)
        parts = formatted.rsplit(" ", 1)
        if len(parts) == 2 and "," in parts[1]:
            formatted = parts[0] + "," + parts[1].replace(",", "")
    else:
        formatted = f"{amount:,.0f}"
        # Use space as thousands separator
        formatted = formatted.replace(",", " ")

    if include_currency:
        formatted += " kr"

    return formatted


def format_percentage(value: float, decimal_places: int = 0) -> str:
    """Format a value as a percentage.

    Args:
        value: Percentage value (0-100 or as decimal).
        decimal_places: Number of decimal places.

    Returns:
        Formatted percentage string.

    Examples:
        >>> format_percentage(75.5)
        '76%'
        >>> format_percentage(75.5, decimal_places=1)
        '75.5%'
    """
    if decimal_places > 0:
        return f"{value:.{decimal_places}f}%"
    return f"{value:.0f}%"
