from typing import Final

IDENTITY_TIMEOUT: Final[float] = 5.0
SERVER_NAME: Final[str] = "portal-service"
API_PATH: Final[str] = "/v1"
PREFERENCES_PATH: Final[str] = "/v1/me/preferences"

__all__ = ["API_PATH", "IDENTITY_TIMEOUT", "PREFERENCES_PATH", "SERVER_NAME"]
