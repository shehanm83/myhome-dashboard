"""Google Calendar sync service.

Implements OAuth2 authentication and incremental sync with Google Calendar API.
"""

import logging
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from sqlalchemy.orm import Session

from src.config import get_settings
from src.models.event import Event
from src.models.settings import SystemSettings

logger = logging.getLogger(__name__)

# OAuth2 scopes for Google Calendar read-only access
SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]

# Paths for credentials and token files
CREDENTIALS_FILE = Path("credentials.json")
TOKEN_FILE = Path("token.json")


class CalendarSyncError(Exception):
    """Exception raised when calendar sync fails."""

    pass


class CalendarSyncService:
    """Service for syncing events from Google Calendar.

    Uses OAuth2 for authentication and incremental sync with syncToken
    to minimize API calls and bandwidth.
    """

    def __init__(self, db: Session):
        """Initialize the calendar sync service.

        Args:
            db: Database session.
        """
        self.db = db
        self._service = None
        self._credentials = None

    @property
    def is_configured(self) -> bool:
        """Check if Google Calendar credentials are configured."""
        return CREDENTIALS_FILE.exists()

    @property
    def is_authenticated(self) -> bool:
        """Check if we have valid authentication tokens."""
        if not TOKEN_FILE.exists():
            return False

        try:
            creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
            return creds.valid or creds.expired and creds.refresh_token
        except Exception:
            return False

    def _get_credentials(self) -> Optional[Credentials]:
        """Get or refresh OAuth2 credentials.

        Returns:
            Valid Credentials object or None if authentication fails.
        """
        if self._credentials and self._credentials.valid:
            return self._credentials

        creds = None

        # Load existing token
        if TOKEN_FILE.exists():
            try:
                creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
            except Exception as e:
                logger.warning(f"Failed to load token file: {e}")

        # Refresh expired credentials
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
                self._save_token(creds)
                logger.info("Refreshed expired credentials")
            except Exception as e:
                logger.warning(f"Failed to refresh credentials: {e}")
                creds = None

        self._credentials = creds
        return creds

    def _save_token(self, creds: Credentials) -> None:
        """Save credentials to token file.

        Args:
            creds: Credentials to save.
        """
        try:
            TOKEN_FILE.write_text(creds.to_json())
            logger.info("Saved token to file")
        except Exception as e:
            logger.error(f"Failed to save token: {e}")

    def run_oauth_flow(self) -> bool:
        """Run the OAuth2 authorization flow.

        This should be run interactively to authorize the application.
        Opens a browser for user consent.

        Returns:
            True if authorization was successful, False otherwise.
        """
        if not self.is_configured:
            logger.error("credentials.json not found. Download from Google Cloud Console.")
            return False

        try:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_FILE), SCOPES
            )
            creds = flow.run_local_server(port=0)
            self._save_token(creds)
            self._credentials = creds
            logger.info("OAuth2 authorization successful")
            return True
        except Exception as e:
            logger.error(f"OAuth2 flow failed: {e}")
            return False

    def _get_service(self):
        """Get or create Google Calendar API service.

        Returns:
            Google Calendar API service or None if not authenticated.
        """
        if self._service:
            return self._service

        creds = self._get_credentials()
        if not creds:
            return None

        try:
            self._service = build("calendar", "v3", credentials=creds)
            return self._service
        except Exception as e:
            logger.error(f"Failed to build Calendar service: {e}")
            return None

    def _get_sync_token(self) -> Optional[str]:
        """Get the stored sync token from settings.

        Returns:
            Sync token string or None if not set.
        """
        setting = (
            self.db.query(SystemSettings)
            .filter_by(key="calendar_sync_token")
            .first()
        )
        return setting.value if setting and setting.value else None

    def _save_sync_token(self, token: str) -> None:
        """Save sync token to settings.

        Args:
            token: Sync token to save.
        """
        setting = (
            self.db.query(SystemSettings)
            .filter_by(key="calendar_sync_token")
            .first()
        )
        if setting:
            setting.value = token
        else:
            setting = SystemSettings(key="calendar_sync_token", value=token)
            self.db.add(setting)
        self.db.commit()
        logger.debug(f"Saved sync token: {token[:20]}...")

    def _clear_sync_token(self) -> None:
        """Clear the stored sync token."""
        setting = (
            self.db.query(SystemSettings)
            .filter_by(key="calendar_sync_token")
            .first()
        )
        if setting:
            setting.value = ""
            self.db.commit()
        logger.info("Cleared sync token for full resync")

    def sync_calendar(
        self, calendar_id: str = "primary", full_sync: bool = False
    ) -> dict:
        """Sync events from Google Calendar.

        Uses incremental sync with syncToken when available to minimize
        API calls. Falls back to full sync on 410 GONE response.

        Args:
            calendar_id: Google Calendar ID to sync. Defaults to "primary".
            full_sync: Force a full sync instead of incremental.

        Returns:
            Dict with sync results:
                - synced: Number of events synced/updated
                - deleted: Number of events deleted
                - errors: List of error messages
        """
        service = self._get_service()
        if not service:
            raise CalendarSyncError("Not authenticated with Google Calendar")

        results = {"synced": 0, "deleted": 0, "errors": []}
        sync_token = None if full_sync else self._get_sync_token()

        try:
            events_synced, events_deleted, new_sync_token = self._fetch_and_sync_events(
                service, calendar_id, sync_token
            )
            results["synced"] = events_synced
            results["deleted"] = events_deleted

            if new_sync_token:
                self._save_sync_token(new_sync_token)

        except HttpError as e:
            if e.resp.status == 410:
                # Sync token expired, perform full sync
                logger.warning("Sync token expired, performing full sync")
                self._clear_sync_token()
                return self.sync_calendar(calendar_id, full_sync=True)
            else:
                logger.error(f"Google Calendar API error: {e}")
                results["errors"].append(str(e))

        except Exception as e:
            logger.error(f"Calendar sync failed: {e}")
            results["errors"].append(str(e))

        return results

    def _fetch_and_sync_events(
        self,
        service,
        calendar_id: str,
        sync_token: Optional[str],
    ) -> tuple[int, int, Optional[str]]:
        """Fetch and sync events from Google Calendar.

        Args:
            service: Google Calendar API service.
            calendar_id: Calendar ID to sync.
            sync_token: Sync token for incremental sync.

        Returns:
            Tuple of (events_synced, events_deleted, new_sync_token).
        """
        events_synced = 0
        events_deleted = 0
        page_token = None
        new_sync_token = None

        # Build base request parameters
        request_params = {
            "calendarId": calendar_id,
            "singleEvents": True,
            "orderBy": "startTime",
            "maxResults": 250,
        }

        if sync_token:
            request_params["syncToken"] = sync_token
            request_params["showDeleted"] = True
        else:
            # Full sync: only get events from now onwards
            now = datetime.now(timezone.utc).isoformat()
            request_params["timeMin"] = now
            # Get events for the next 90 days
            time_max = (datetime.now(timezone.utc) + timedelta(days=90)).isoformat()
            request_params["timeMax"] = time_max

        while True:
            if page_token:
                request_params["pageToken"] = page_token

            response = service.events().list(**request_params).execute()

            for event_data in response.get("items", []):
                try:
                    if event_data.get("status") == "cancelled":
                        # Delete cancelled events
                        deleted = self._delete_event(event_data["id"])
                        if deleted:
                            events_deleted += 1
                    else:
                        # Upsert event
                        self._upsert_event(event_data, calendar_id)
                        events_synced += 1
                except Exception as e:
                    logger.error(f"Failed to process event {event_data.get('id')}: {e}")

            self.db.commit()

            page_token = response.get("nextPageToken")
            if not page_token:
                new_sync_token = response.get("nextSyncToken")
                break

        logger.info(
            f"Calendar sync complete: {events_synced} synced, {events_deleted} deleted"
        )
        return events_synced, events_deleted, new_sync_token

    def _upsert_event(self, event_data: dict, calendar_id: str) -> Event:
        """Insert or update an event from Google Calendar data.

        Args:
            event_data: Event data from Google Calendar API.
            calendar_id: Source calendar ID.

        Returns:
            The created or updated Event model.
        """
        google_id = event_data["id"]

        # Parse start/end times
        start = event_data.get("start", {})
        end = event_data.get("end", {})

        # Handle all-day vs timed events
        all_day = "date" in start
        if all_day:
            start_time = datetime.fromisoformat(start["date"])
            end_time = datetime.fromisoformat(end["date"])
            # Make timezone-aware
            start_time = start_time.replace(tzinfo=timezone.utc)
            end_time = end_time.replace(tzinfo=timezone.utc)
        else:
            start_time = datetime.fromisoformat(
                start["dateTime"].replace("Z", "+00:00")
            )
            end_time = datetime.fromisoformat(end["dateTime"].replace("Z", "+00:00"))

        # Find existing event or create new one
        event = self.db.query(Event).filter_by(google_id=google_id).first()

        if event:
            # Update existing event
            event.title = event_data.get("summary", "(No title)")
            event.start_time = start_time
            event.end_time = end_time
            event.all_day = all_day
            event.calendar_id = calendar_id
            event.synced_at = datetime.now(timezone.utc)
        else:
            # Create new event
            event = Event(
                google_id=google_id,
                title=event_data.get("summary", "(No title)"),
                start_time=start_time,
                end_time=end_time,
                all_day=all_day,
                calendar_id=calendar_id,
            )
            self.db.add(event)

        return event

    def _delete_event(self, google_id: str) -> bool:
        """Delete an event by its Google Calendar ID.

        Args:
            google_id: Google Calendar event ID.

        Returns:
            True if event was deleted, False if not found.
        """
        event = self.db.query(Event).filter_by(google_id=google_id).first()
        if event:
            self.db.delete(event)
            return True
        return False


def get_sync_interval_with_jitter(base_minutes: int = 5) -> int:
    """Get sync interval with random jitter to prevent burst traffic.

    Adds +/- 25% jitter to the base interval.

    Args:
        base_minutes: Base interval in minutes. Defaults to 5.

    Returns:
        Interval in seconds with jitter applied.
    """
    jitter_factor = 1 + (random.random() - 0.5) * 0.5  # 0.75 to 1.25
    return int(base_minutes * 60 * jitter_factor)
