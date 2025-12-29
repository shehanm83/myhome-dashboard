"""PIN entry dialog component.

Provides a modal dialog for entering PINs to access protected views.
"""

import logging
from typing import Optional

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

logger = logging.getLogger(__name__)


class PinButton(QPushButton):
    """Styled button for PIN entry keypad."""

    def __init__(self, text: str, parent: Optional[QWidget] = None) -> None:
        """Initialize PIN button.

        Args:
            text: Button text (digit or action).
            parent: Parent widget.
        """
        super().__init__(text, parent)

        self.setFixedSize(70, 60)
        self.setFont(QFont("", 24))
        self.setStyleSheet("""
            QPushButton {
                background-color: #2d2d44;
                color: #eaeaea;
                border: 1px solid #4a4a6a;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #3d3d5c;
            }
            QPushButton:pressed {
                background-color: #4a90d9;
            }
        """)


class PinDialog(QDialog):
    """Modal dialog for PIN entry.

    Provides a numeric keypad for entering 4-6 digit PINs.
    Supports lockout display when too many attempts have been made.

    Signals:
        pin_entered: Emitted when a complete PIN is submitted.
        cancelled: Emitted when the dialog is cancelled.
    """

    pin_entered = Signal(str)  # PIN string
    cancelled = Signal()

    # PIN length constraints
    MIN_PIN_LENGTH = 4
    MAX_PIN_LENGTH = 6

    def __init__(
        self,
        view_name: str = "",
        parent: Optional[QWidget] = None,
    ) -> None:
        """Initialize the PIN dialog.

        Args:
            view_name: Name of the protected view (for display).
            parent: Parent widget.
        """
        super().__init__(parent)

        self._view_name = view_name
        self._pin = ""
        self._error_message = ""
        self._is_locked = False
        self._lockout_remaining = 0
        self._lockout_timer: Optional[QTimer] = None

        self._setup_ui()
        self._connect_signals()

        # Modal dialog settings
        self.setModal(True)
        self.setWindowTitle("Enter PIN")
        self.setWindowFlags(
            Qt.WindowType.Dialog
            | Qt.WindowType.FramelessWindowHint
        )

    def _setup_ui(self) -> None:
        """Set up the UI components."""
        self.setStyleSheet("""
            QDialog {
                background-color: #1a1a2e;
                border: 2px solid #4a90d9;
                border-radius: 12px;
            }
        """)
        self.setFixedSize(320, 480)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        # Title
        title = QLabel("Enter PIN")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("", 20, QFont.Weight.Bold))
        title.setStyleSheet("color: #eaeaea;")
        layout.addWidget(title)

        # View name subtitle
        if self._view_name:
            subtitle = QLabel(f"to access {self._view_name}")
            subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
            subtitle.setStyleSheet("color: #9e9e9e; font-size: 14px;")
            layout.addWidget(subtitle)

        # PIN display
        self._pin_display = QLineEdit()
        self._pin_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._pin_display.setReadOnly(True)
        self._pin_display.setEchoMode(QLineEdit.EchoMode.Password)
        self._pin_display.setMaxLength(self.MAX_PIN_LENGTH)
        self._pin_display.setStyleSheet("""
            QLineEdit {
                background-color: #2d2d44;
                color: #eaeaea;
                border: 2px solid #4a4a6a;
                border-radius: 8px;
                padding: 12px;
                font-size: 28px;
                letter-spacing: 8px;
            }
            QLineEdit:focus {
                border-color: #4a90d9;
            }
        """)
        layout.addWidget(self._pin_display)

        # Error message label
        self._error_label = QLabel("")
        self._error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._error_label.setStyleSheet("""
            QLabel {
                color: #f44336;
                font-size: 14px;
                min-height: 20px;
            }
        """)
        layout.addWidget(self._error_label)

        # Keypad
        keypad_widget = self._create_keypad()
        layout.addWidget(keypad_widget)

        # Action buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)

        self._cancel_btn = QPushButton("Cancel")
        self._cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #4a4a6a;
                color: #eaeaea;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #5a5a7a;
            }
        """)
        button_layout.addWidget(self._cancel_btn)

        self._submit_btn = QPushButton("Submit")
        self._submit_btn.setEnabled(False)
        self._submit_btn.setStyleSheet("""
            QPushButton {
                background-color: #4a90d9;
                color: #ffffff;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #5aa0e9;
            }
            QPushButton:disabled {
                background-color: #3d3d5c;
                color: #6e6e8e;
            }
        """)
        button_layout.addWidget(self._submit_btn)

        layout.addLayout(button_layout)

    def _create_keypad(self) -> QWidget:
        """Create the numeric keypad widget.

        Returns:
            Widget containing the keypad buttons.
        """
        keypad = QWidget()
        layout = QGridLayout(keypad)
        layout.setSpacing(8)

        # Digit buttons 1-9
        for i, digit in enumerate("123456789"):
            btn = PinButton(digit)
            btn.clicked.connect(lambda checked, d=digit: self._on_digit(d))
            row, col = divmod(i, 3)
            layout.addWidget(btn, row, col)

        # Clear button
        clear_btn = PinButton("C")
        clear_btn.setStyleSheet(clear_btn.styleSheet().replace(
            "background-color: #2d2d44",
            "background-color: #8b4a4a"
        ))
        clear_btn.clicked.connect(self._on_clear)
        layout.addWidget(clear_btn, 3, 0)

        # Zero button
        zero_btn = PinButton("0")
        zero_btn.clicked.connect(lambda: self._on_digit("0"))
        layout.addWidget(zero_btn, 3, 1)

        # Backspace button
        backspace_btn = PinButton("<")
        backspace_btn.clicked.connect(self._on_backspace)
        layout.addWidget(backspace_btn, 3, 2)

        return keypad

    def _connect_signals(self) -> None:
        """Connect internal signals."""
        self._cancel_btn.clicked.connect(self._on_cancel)
        self._submit_btn.clicked.connect(self._on_submit)

    def _on_digit(self, digit: str) -> None:
        """Handle digit button press.

        Args:
            digit: The digit that was pressed.
        """
        if len(self._pin) < self.MAX_PIN_LENGTH:
            self._pin += digit
            self._update_display()
            self._clear_error()

    def _on_backspace(self) -> None:
        """Handle backspace button press."""
        if self._pin:
            self._pin = self._pin[:-1]
            self._update_display()

    def _on_clear(self) -> None:
        """Handle clear button press."""
        self._pin = ""
        self._update_display()
        self._clear_error()

    def _on_cancel(self) -> None:
        """Handle cancel button press."""
        self.cancelled.emit()
        self.reject()

    def _on_submit(self) -> None:
        """Handle submit button press."""
        if len(self._pin) >= self.MIN_PIN_LENGTH:
            self.pin_entered.emit(self._pin)

    def _update_display(self) -> None:
        """Update the PIN display and submit button state."""
        self._pin_display.setText(self._pin)
        self._submit_btn.setEnabled(len(self._pin) >= self.MIN_PIN_LENGTH)

    def _clear_error(self) -> None:
        """Clear the error message."""
        self._error_label.setText("")
        self._error_message = ""

    def show_error(self, message: str) -> None:
        """Display an error message.

        Args:
            message: Error message to display.
        """
        self._error_message = message
        self._error_label.setText(message)
        # Clear PIN on error
        self._pin = ""
        self._update_display()
        logger.debug(f"PIN dialog error: {message}")

    def reset(self) -> None:
        """Reset the dialog to initial state."""
        self._pin = ""
        self._clear_error()
        self._update_display()

    @property
    def pin(self) -> str:
        """Get the current PIN value."""
        return self._pin

    def set_view_name(self, name: str) -> None:
        """Update the view name displayed.

        Args:
            name: New view name to display.
        """
        self._view_name = name

    def show_remaining_attempts(self, remaining: int) -> None:
        """Display remaining attempts before lockout.

        Args:
            remaining: Number of attempts remaining.
        """
        if remaining <= 2:
            # Show warning for low remaining attempts
            self._error_label.setStyleSheet("""
                QLabel {
                    color: #ff9800;
                    font-size: 14px;
                    min-height: 20px;
                }
            """)
            self._error_label.setText(f"Warning: {remaining} attempt(s) remaining")
        else:
            self._error_label.setStyleSheet("""
                QLabel {
                    color: #f44336;
                    font-size: 14px;
                    min-height: 20px;
                }
            """)
            self._error_label.setText(f"Incorrect PIN. {remaining} attempt(s) remaining")

        # Clear PIN on error
        self._pin = ""
        self._update_display()

    def show_lockout(self, remaining_seconds: int) -> None:
        """Display lockout state with countdown timer.

        Args:
            remaining_seconds: Seconds until lockout expires.
        """
        self._is_locked = True
        self._lockout_remaining = remaining_seconds

        # Disable input
        self._set_input_enabled(False)

        # Update error label with lockout message
        self._error_label.setStyleSheet("""
            QLabel {
                color: #f44336;
                font-size: 14px;
                min-height: 20px;
                font-weight: bold;
            }
        """)
        self._update_lockout_display()

        # Start countdown timer
        if self._lockout_timer is None:
            self._lockout_timer = QTimer(self)
            self._lockout_timer.timeout.connect(self._on_lockout_tick)

        self._lockout_timer.start(1000)  # Update every second

        logger.info(f"PIN dialog locked for {remaining_seconds} seconds")

    def _update_lockout_display(self) -> None:
        """Update the lockout countdown display."""
        minutes = self._lockout_remaining // 60
        seconds = self._lockout_remaining % 60

        if minutes > 0:
            time_str = f"{minutes}m {seconds}s"
        else:
            time_str = f"{seconds}s"

        self._error_label.setText(f"Locked. Try again in {time_str}")

    def _on_lockout_tick(self) -> None:
        """Handle lockout timer tick."""
        self._lockout_remaining -= 1

        if self._lockout_remaining <= 0:
            # Lockout expired
            self._clear_lockout()
        else:
            self._update_lockout_display()

    def _clear_lockout(self) -> None:
        """Clear the lockout state."""
        self._is_locked = False
        self._lockout_remaining = 0

        if self._lockout_timer:
            self._lockout_timer.stop()

        # Re-enable input
        self._set_input_enabled(True)

        # Clear error display
        self._error_label.setStyleSheet("""
            QLabel {
                color: #f44336;
                font-size: 14px;
                min-height: 20px;
            }
        """)
        self._clear_error()

        logger.debug("PIN dialog lockout cleared")

    def _set_input_enabled(self, enabled: bool) -> None:
        """Enable or disable PIN input controls.

        Args:
            enabled: Whether to enable input.
        """
        self._submit_btn.setEnabled(enabled and len(self._pin) >= self.MIN_PIN_LENGTH)
        self._pin_display.setEnabled(enabled)

        # Disable/enable keypad buttons
        # Find all PinButton widgets and disable them
        for child in self.findChildren(PinButton):
            child.setEnabled(enabled)

    @property
    def is_locked(self) -> bool:
        """Check if dialog is in lockout state."""
        return self._is_locked
