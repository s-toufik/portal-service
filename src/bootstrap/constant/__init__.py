from typing import Final

IDENTITY_TIMEOUT: Final[float] = 5.0
SERVER_NAME: Final[str] = "portal-service"
API_PATH: Final[str] = "/v1"
PREFERENCES_PATH: Final[str] = "/v1/me/preferences"
ISSUES_PATH: Final[str] = "/v1/issues"

__all__ = ["API_PATH", "IDENTITY_TIMEOUT", "ISSUES_PATH", "PREFERENCES_PATH", "SERVER_NAME"]
