"""Error handling middleware for FastAPI.

Provides centralized exception handling and error response formatting.
"""

import logging
import time
from typing import Callable

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """Middleware that catches unhandled exceptions and returns error responses."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and handle any exceptions.

        Args:
            request: Incoming request.
            call_next: Next middleware or route handler.

        Returns:
            Response from handler or error response.
        """
        try:
            return await call_next(request)
        except Exception as exc:
            logger.exception(f"Unhandled exception: {exc}")
            return JSONResponse(
                status_code=500,
                content={
                    "error": "internal_server_error",
                    "message": "An unexpected error occurred",
                    "details": None,
                },
            )


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware that logs request details and timing."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request with logging.

        Args:
            request: Incoming request.
            call_next: Next middleware or route handler.

        Returns:
            Response from handler.
        """
        start_time = time.time()

        # Log request
        logger.debug(f"Request: {request.method} {request.url.path}")

        response = await call_next(request)

        # Calculate duration
        duration = (time.time() - start_time) * 1000

        # Log response
        logger.info(
            f"{request.method} {request.url.path} "
            f"- {response.status_code} "
            f"- {duration:.2f}ms"
        )

        return response


def setup_middleware(app: FastAPI) -> None:
    """Configure all middleware for the application.

    Args:
        app: FastAPI application instance.
    """
    # Add error handler first (outermost)
    app.add_middleware(ErrorHandlerMiddleware)

    # Add request logging
    app.add_middleware(RequestLoggingMiddleware)
