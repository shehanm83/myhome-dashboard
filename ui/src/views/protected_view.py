"""Protected view wrapper.

Provides PIN-protected access to sensitive views.
"""

import logging
from typing import Optional, Type

from PySide6.QtCore import QObject, Signal, Slot
from PySide6.QtWidgets import QLabel, QStackedWidget, QVBoxLayout, QWidget

from src.components.pin_dialog import PinDialog
from src.services.api_client import APIClient
from src.theme import ThemeManager
from src.views.base_view import BaseView

logger = logging.getLogger(__name__)


class ProtectedView(BaseView):
    """Wrapper that adds PIN protection to any view.

    Shows a PIN entry dialog before displaying the protected content.
    No lockout policy - unlimited retry attempts per specification.

    Signals:
        access_granted: Emitted when PIN verification succeeds.
        access_denied: Emitted when user cancels PIN entry.
    """

    access_granted = Signal()
    access_denied = Signal()

    def __init__(
        self,
        view_name: str,
        display_name: str,
        content_view_class: Type[BaseView],
        api_client: Optional[APIClient] = None,
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the protected view.

        Args:
            view_name: Backend view identifier (e.g., 'budget', 'private_notes').
            display_name: Human-readable name for display.
            content_view_class: Class of the actual content view to show.
            api_client: API client for PIN verification.
            parent: Parent widget.
        """
        super().__init__(parent, show_nav_bar=False)

        self._view_name = view_name
        self._display_name = display_name
        self._content_view_class = content_view_class
        self._api_client = api_client
        self._is_verified = False
        self._content_view: Optional[BaseView] = None
        self._pin_dialog: Optional[PinDialog] = None

        self._setup_protected_ui()

    def _setup_protected_ui(self) -> None:
        """Set up the protected view UI."""
        # Clear content layout
        while self._content_layout.count():
            item = self._content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # Create stacked widget to switch between lock screen and content
        self._stack = QStackedWidget()
        self._content_layout.addWidget(self._stack)

        # Lock screen (shown when not verified)
        self._lock_screen = self._create_lock_screen()
        self._stack.addWidget(self._lock_screen)

        # Content will be added on first successful verification
        self._content_container = QWidget()
        self._content_layout_inner = QVBoxLayout(self._content_container)
        self._content_layout_inner.setContentsMargins(0, 0, 0, 0)
        self._stack.addWidget(self._content_container)

    def _create_lock_screen(self) -> QWidget:
        """Create the lock screen widget.

        Returns:
            Widget showing locked state.
        """
        theme = ThemeManager.get_theme()

        lock_screen = QWidget()
        layout = QVBoxLayout(lock_screen)
        layout.setContentsMargins(40, 40, 40, 40)

        # Lock icon (using text for simplicity)
        lock_icon = QLabel("🔒")
        lock_icon.setStyleSheet("font-size: 72px;")
        lock_icon.setAlignment(layout.alignment())
        layout.addStretch()
        layout.addWidget(lock_icon)

        # Protected view name
        title = QLabel(f"Protected: {self._display_name}")
        title.setFont(self.create_title_font(24))
        title.setStyleSheet(f"color: {theme.text_primary};")
        layout.addWidget(title)

        # Instruction
        instruction = QLabel("Tap to enter PIN")
        instruction.setFont(self.create_body_font(16))
        instruction.setStyleSheet(f"color: {theme.accent_primary};")
        layout.addWidget(instruction)

        layout.addStretch()

        return lock_screen

    def set_api_client(self, api_client: APIClient) -> None:
        """Set the API client for PIN verification.

        Args:
            api_client: API client instance.
        """
        self._api_client = api_client

    def on_activated(self) -> None:
        """Handle view activation - show PIN dialog if not verified."""
        if not self._is_verified:
            self._show_pin_dialog()

    def on_deactivated(self) -> None:
        """Handle view deactivation - always lock the view.

        Per specification, PIN is required every time the budget panel
        is accessed. No session persistence.
        """
        # Always lock on deactivation - PIN required every access
        self.lock()

    def mousePressEvent(self, event) -> None:
        """Handle mouse press to show PIN dialog."""
        if not self._is_verified:
            self._show_pin_dialog()
        super().mousePressEvent(event)

    def _show_pin_dialog(self) -> None:
        """Show the PIN entry dialog."""
        if self._pin_dialog is None:
            self._pin_dialog = PinDialog(self._display_name, self)
            self._pin_dialog.pin_entered.connect(self._on_pin_entered)
            self._pin_dialog.cancelled.connect(self._on_pin_cancelled)

        self._pin_dialog.reset()
        self._pin_dialog.show()

    @Slot(str)
    def _on_pin_entered(self, pin: str) -> None:
        """Handle PIN submission.

        Args:
            pin: The entered PIN.
        """
        if self._api_client is None:
            logger.error("No API client set for PIN verification")
            self._pin_dialog.show_error("Configuration error")
            return

        # Don't attempt verification if already locked
        if self._pin_dialog and self._pin_dialog.is_locked:
            return

        # Verify PIN with backend
        try:
            result = self._api_client.verify_pin(self._view_name, pin)
            if result and result.get("valid"):
                self._on_verification_success()
            else:
                # Check for remaining attempts info
                remaining = result.get("remaining_attempts") if result else None
                self._on_verification_failure(remaining)
        except Exception as e:
            # Check if this is a lockout response (429)
            if hasattr(e, "status_code") and e.status_code == 429:
                self._handle_lockout_response(e)
            else:
                logger.error(f"PIN verification error: {e}")
                self._pin_dialog.show_error("Verification failed")

    def _on_verification_success(self) -> None:
        """Handle successful PIN verification."""
        self._is_verified = True

        # Close dialog
        if self._pin_dialog:
            self._pin_dialog.accept()

        # Create content view if not exists
        if self._content_view is None:
            self._content_view = self._content_view_class()
            # Pass API client to content view if it supports it
            if hasattr(self._content_view, 'set_api_client') and self._api_client:
                self._content_view.set_api_client(self._api_client)
            # Forward navigation signals from content view
            if hasattr(self._content_view, 'navigation_requested'):
                self._content_view.navigation_requested.connect(self.navigation_requested.emit)
            self._content_layout_inner.addWidget(self._content_view)

        # Show content
        self._stack.setCurrentWidget(self._content_container)

        # Activate content view
        if hasattr(self._content_view, 'activate'):
            self._content_view.activate()

        self.access_granted.emit()
        logger.info(f"Access granted to protected view: {self._view_name}")

    def _on_verification_failure(self, remaining_attempts: Optional[int] = None) -> None:
        """Handle failed PIN verification.

        Args:
            remaining_attempts: Number of attempts remaining before lockout.
        """
        if self._pin_dialog:
            if remaining_attempts is not None:
                self._pin_dialog.show_remaining_attempts(remaining_attempts)
            else:
                self._pin_dialog.show_error("Incorrect PIN")
        logger.debug(f"Invalid PIN attempt for view: {self._view_name}")

    def _handle_lockout_response(self, error: Exception) -> None:
        """Handle 429 lockout response from API.

        Args:
            error: The API error containing lockout info.
        """
        # Try to extract remaining seconds from error message or response
        remaining_seconds = 300  # Default 5 minutes

        # The APIError includes the response text, try to parse it
        try:
            import json
            error_str = str(error)
            # Try to find JSON in error message
            if "remaining_seconds" in error_str:
                # Extract JSON from error string
                start = error_str.find("{")
                end = error_str.rfind("}") + 1
                if start >= 0 and end > start:
                    lockout_data = json.loads(error_str[start:end])
                    remaining_seconds = lockout_data.get("remaining_seconds", 300)
        except (json.JSONDecodeError, ValueError):
            pass

        if self._pin_dialog:
            self._pin_dialog.show_lockout(remaining_seconds)

        logger.warning(f"View {self._view_name} locked for {remaining_seconds} seconds")

    @Slot()
    def _on_pin_cancelled(self) -> None:
        """Handle PIN dialog cancellation."""
        self.access_denied.emit()
        self.navigation_requested.emit("clock")  # Return to clock
        logger.debug(f"PIN entry cancelled for view: {self._view_name}")

    def lock(self) -> None:
        """Lock the view, requiring PIN re-entry."""
        self._is_verified = False
        self._stack.setCurrentWidget(self._lock_screen)

        # Deactivate content view
        if self._content_view and hasattr(self._content_view, 'deactivate'):
            self._content_view.deactivate()

        logger.debug(f"Protected view locked: {self._view_name}")

    @property
    def is_verified(self) -> bool:
        """Check if view is currently verified."""
        return self._is_verified

    @property
    def content_view(self) -> Optional[BaseView]:
        """Get the content view instance."""
        return self._content_view


class ProtectedViewFactory:
    """Factory for creating protected view instances."""

    def __init__(self, api_client: APIClient) -> None:
        """Initialize the factory.

        Args:
            api_client: API client for PIN verification.
        """
        self._api_client = api_client

    def create(
        self,
        view_name: str,
        display_name: str,
        content_view_class: Type[BaseView],
    ) -> ProtectedView:
        """Create a protected view instance.

        Args:
            view_name: Backend view identifier.
            display_name: Human-readable name.
            content_view_class: Content view class.

        Returns:
            Configured ProtectedView instance.
        """
        view = ProtectedView(
            view_name=view_name,
            display_name=display_name,
            content_view_class=content_view_class,
            api_client=self._api_client,
        )
        return view
