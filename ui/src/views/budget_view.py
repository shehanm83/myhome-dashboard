"""Budget view for displaying budget panel.

Shows budget categories with allocations, spending, and progress bars.
This view is wrapped in ProtectedView for PIN protection.
"""

import logging
from datetime import datetime
from decimal import Decimal
from typing import Optional

from PySide6.QtCore import Qt, Slot
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from src.components.budget_card import BudgetCard
from src.components.glass_card import GlassCard
from src.components.monthly_overview_chart import MonthlyOverviewSection
from src.components.utilities_section import UtilitiesSection
from src.services.api_client import APIClient
from src.theme import ThemeManager
from src.views.base_view import BaseView

logger = logging.getLogger(__name__)


class BudgetView(BaseView):
    """View displaying the budget panel.

    Shows:
    - Header with current month and last updated time
    - 3 category cards with progress bars
    - Utilities section (placeholder for Phase 6)
    - Monthly overview chart (placeholder for Phase 7)
    """

    SHOW_NAV_BAR = True

    def __init__(
        self,
        parent: Optional[QWidget] = None,
        api_client: Optional[APIClient] = None,
    ) -> None:
        """Initialize the budget view.

        Args:
            parent: Parent widget.
            api_client: API client for fetching budget data.
        """
        super().__init__(parent)

        self._api_client = api_client
        self._category_cards: list[BudgetCard] = []
        self._is_loading = False

        self._setup_ui()

    def set_api_client(self, api_client: APIClient) -> None:
        """Set the API client.

        Args:
            api_client: API client instance.
        """
        self._api_client = api_client

    def _setup_ui(self) -> None:
        """Set up the budget view UI."""
        theme = ThemeManager.get_theme()

        # Header section
        header_widget = QWidget()
        header_layout = QVBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 16)
        header_layout.setSpacing(4)

        # Month/Year title
        self._month_label = QLabel()
        self._month_label.setFont(self.create_title_font(28))
        self._month_label.setStyleSheet(f"color: {theme.text_primary};")
        header_layout.addWidget(self._month_label)

        # Last updated subtitle
        self._updated_label = QLabel()
        self._updated_label.setFont(self.create_body_font(12))
        self._updated_label.setStyleSheet(f"color: {theme.text_secondary};")
        header_layout.addWidget(self._updated_label)

        self._content_layout.addWidget(header_widget)

        # Create scroll area for content
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: transparent;
            }
            QScrollArea > QWidget > QWidget {
                background-color: transparent;
            }
        """)

        # Scroll content widget
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background-color: transparent;")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setContentsMargins(0, 0, 0, 0)
        scroll_layout.setSpacing(16)

        # Category cards container
        self._cards_container = QWidget()
        self._cards_layout = QVBoxLayout(self._cards_container)
        self._cards_layout.setContentsMargins(0, 0, 0, 0)
        self._cards_layout.setSpacing(12)
        scroll_layout.addWidget(self._cards_container)

        # Create 3 budget cards
        for _ in range(3):
            card = BudgetCard()
            self._category_cards.append(card)
            self._cards_layout.addWidget(card)

        # Utilities section
        self._utilities_section = UtilitiesSection()
        scroll_layout.addWidget(self._utilities_section)

        # Monthly overview chart
        self._monthly_overview = MonthlyOverviewSection()
        scroll_layout.addWidget(self._monthly_overview)

        # Add stretch at bottom
        scroll_layout.addStretch()

        scroll_area.setWidget(scroll_content)
        self._content_layout.addWidget(scroll_area, stretch=1)

        # Loading overlay
        self._loading_label = QLabel("Loading...")
        self._loading_label.setFont(self.create_body_font(16))
        self._loading_label.setStyleSheet(f"color: {theme.text_secondary};")
        self._loading_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._loading_label.hide()
        self._content_layout.addWidget(self._loading_label)

        # Error label
        self._error_label = QLabel()
        self._error_label.setFont(self.create_body_font(14))
        self._error_label.setStyleSheet("color: #f44336;")
        self._error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._error_label.setWordWrap(True)
        self._error_label.hide()
        self._content_layout.addWidget(self._error_label)

        # Set initial state
        self._set_loading(False)
        self._update_header("", None)

    def _update_header(
        self,
        current_month: str,
        last_updated: Optional[datetime],
    ) -> None:
        """Update the header display.

        Args:
            current_month: Current month in YYYY-MM format.
            last_updated: Last data update timestamp.
        """
        if current_month:
            # Parse month string (YYYY-MM)
            try:
                year, month = current_month.split("-")
                month_names = [
                    "", "January", "February", "March", "April", "May", "June",
                    "July", "August", "September", "October", "November", "December"
                ]
                month_name = month_names[int(month)]
                self._month_label.setText(f"{month_name} {year}")
            except (ValueError, IndexError):
                self._month_label.setText(current_month)
        else:
            self._month_label.setText("Budget")

        if last_updated:
            updated_str = last_updated.strftime("%b %d, %H:%M")
            self._updated_label.setText(f"Last updated: {updated_str}")
            self._updated_label.show()
        else:
            self._updated_label.hide()

    def _set_loading(self, loading: bool) -> None:
        """Set the loading state.

        Args:
            loading: Whether data is loading.
        """
        self._is_loading = loading
        if loading:
            self._loading_label.show()
            self._cards_container.hide()
            self._error_label.hide()
        else:
            self._loading_label.hide()
            self._cards_container.show()

    def _show_error(self, message: str) -> None:
        """Display an error message.

        Args:
            message: Error message to display.
        """
        self._error_label.setText(message)
        self._error_label.show()
        self._loading_label.hide()

    def on_activated(self) -> None:
        """Handle view activation - fetch budget data."""
        self._fetch_budget_data()

    def _fetch_budget_data(self) -> None:
        """Fetch budget data from the API."""
        if self._api_client is None:
            logger.error("No API client set for budget view")
            self._show_error("Configuration error")
            return

        self._set_loading(True)
        self._error_label.hide()

        try:
            self._api_client.get_budget_summary_async(
                on_success=self._on_budget_data_received,
                on_error=self._on_budget_data_error,
            )
        except Exception as e:
            logger.error(f"Failed to fetch budget data: {e}")
            self._show_error(f"Failed to load data: {e}")
            self._set_loading(False)

    @Slot(object)
    def _on_budget_data_received(self, data: dict) -> None:
        """Handle received budget data.

        Args:
            data: Budget summary data from API.
        """
        self._set_loading(False)

        try:
            # Update header
            current_month = data.get("current_month", "")
            last_updated_str = data.get("last_updated")
            last_updated = None
            if last_updated_str:
                # Parse ISO format datetime
                if isinstance(last_updated_str, str):
                    last_updated = datetime.fromisoformat(
                        last_updated_str.replace("Z", "+00:00")
                    )
                elif isinstance(last_updated_str, datetime):
                    last_updated = last_updated_str

            self._update_header(current_month, last_updated)

            # Update category cards
            categories = data.get("categories", [])
            for i, card in enumerate(self._category_cards):
                if i < len(categories):
                    cat = categories[i]
                    card.set_data(
                        name=cat.get("name", ""),
                        display_name=cat.get("display_name", ""),
                        icon=cat.get("icon", ""),
                        allocation=Decimal(str(cat.get("allocation", 0))),
                        spent=Decimal(str(cat.get("spent", 0))),
                        history=[
                            Decimal(str(h)) for h in cat.get("history", [])
                        ],
                    )
                    card.show()
                else:
                    card.hide()

            # Update utilities section
            electricity = data.get("electricity", {})
            self._utilities_section.set_data(
                latest_bill=Decimal(str(electricity.get("latest_bill", 0))),
                latest_month=electricity.get("latest_month"),
                history=electricity.get("history", []),
            )

            # Update monthly overview chart
            monthly_totals = data.get("monthly_totals", [])
            self._monthly_overview.set_data(monthly_totals)

            logger.debug("Budget data loaded successfully")

        except Exception as e:
            logger.error(f"Error processing budget data: {e}")
            self._show_error(f"Error processing data: {e}")

    @Slot(str)
    def _on_budget_data_error(self, error: str) -> None:
        """Handle budget data fetch error.

        Args:
            error: Error message.
        """
        self._set_loading(False)
        self._show_error(f"Failed to load budget data: {error}")
        logger.error(f"Budget data fetch error: {error}")

    @property
    def utilities_section(self) -> UtilitiesSection:
        """Get the utilities section widget.

        Returns:
            UtilitiesSection widget.
        """
        return self._utilities_section

    @property
    def monthly_overview(self) -> MonthlyOverviewSection:
        """Get the monthly overview section widget.

        Returns:
            MonthlyOverviewSection widget.
        """
        return self._monthly_overview

    @property
    def category_cards(self) -> list[BudgetCard]:
        """Get the category card widgets.

        Returns:
            List of BudgetCard widgets.
        """
        return self._category_cards
