
import json
import time
from pathlib import Path
from typing import Any

import requests
from requests.auth import HTTPBasicAuth

from config import (
    IDOC_DATA_SOURCE,
    MOCK_IDOC_FILE,
    SAP_BASE_URL,
    SAP_CLIENT_ID,
    SAP_CLIENT_SECRET,
    SAP_TOKEN_URL,
)
from logger import get_logger

logger = get_logger("sap_client")


class SAPClient:
    """Fetch IDoc data from mock data or the SAP API."""

    def __init__(self) -> None:
        self.data_source = IDOC_DATA_SOURCE
        self.session = requests.Session()
        self._access_token: str | None = None
        self._token_expires_at = 0.0

    def get_idocs(self) -> list[dict[str, Any]]:
        """Return mock records or retrieve IDoc records from SAP."""

        if self.data_source == "mock":
            return self._get_mock_idocs()

        if self.data_source == "sap":
            raise NotImplementedError(
                "Use get_idoc_details() for the currently "
                "available single-IDoc API endpoint."
            )

        raise ValueError(
            f"Unsupported IDOC_DATA_SOURCE: {self.data_source}"
        )

    def get_access_token(self, force_refresh: bool = False) -> str:
        """Request an OAuth token and cache it until shortly before expiry."""

        if (
            not force_refresh
            and self._access_token
            and time.monotonic() < self._token_expires_at
        ):
            return self._access_token

        if not SAP_CLIENT_ID or not SAP_CLIENT_SECRET:
            raise RuntimeError(
                "SAP_CLIENT_ID and SAP_CLIENT_SECRET must be set in .env."
            )

        try:
            # ASSUMPTION: OAuth client credentials using HTTP Basic Auth.
            # Confirm this authentication format with the API team.
            response = self.session.post(
                SAP_TOKEN_URL,
                auth=HTTPBasicAuth(
                    SAP_CLIENT_ID,
                    SAP_CLIENT_SECRET,
                ),
                data={"grant_type": "client_credentials"},
                headers={
                    "Accept": "application/json",
                    "Content-Type": "application/x-www-form-urlencoded",
                },
                timeout=20,
            )

            if not response.ok:
                logger.error(
                    "OAuth token request failed with HTTP %s",
                    response.status_code,
                )
                response.raise_for_status()

            payload = response.json()
            token = payload.get("access_token")

            if not isinstance(token, str) or not token:
                raise RuntimeError(
                    "OAuth response did not contain a valid access_token."
                )

            expires_in = int(payload.get("expires_in", 3600))

            self._access_token = token
            # Refresh 60 seconds early; use a short buffer for short-lived tokens.
            refresh_buffer = min(60, max(0, expires_in // 10))
            self._token_expires_at = (
                time.monotonic() + max(0, expires_in - refresh_buffer)
            )

            logger.info("OAuth access token acquired successfully")
            return token

        except (requests.RequestException, ValueError) as exc:
            logger.error("OAuth token request could not be completed: %s", exc)
            raise

    def get_idoc_details(
        self, idoc_number: str
    ) -> dict[str, Any]:
        """Fetch one IDoc using a bearer token."""

        if not idoc_number or not str(idoc_number).strip():
            raise ValueError("idoc_number must not be empty.")

        url = f"{SAP_BASE_URL}/IdocDetails"

        for attempt in range(2):
            token = self.get_access_token(
                force_refresh=(attempt == 1)
            )

            try:
                response = self.session.get(
                    url,
                    params={"IdocNumber": str(idoc_number)},
                    headers={
                        "Authorization": f"Bearer {token}",
                        "Accept": "application/json",
                    },
                    timeout=20,
                )

                if response.status_code == 401 and attempt == 0:
                    logger.warning(
                        "IDoc API returned 401; refreshing token once."
                    )
                    self._access_token = None
                    self._token_expires_at = 0.0
                    continue

                if response.status_code == 403:
                    raise PermissionError(
                        "IDoc API returned 403 Forbidden. "
                        "Check application permissions."
                    )

                response.raise_for_status()

                payload = response.json()

                if not isinstance(payload, dict):
                    raise ValueError(
                        "Expected a JSON object from the IDoc API."
                    )

                return payload

            except requests.RequestException as exc:
                logger.error(
                    "IDoc API request failed for IDoc %s: %s",
                    idoc_number,
                    exc,
                )
                raise

        raise RuntimeError(
            "IDoc API still returned 401 after refreshing the token."
        )

    def test_api_connection(
        self, idoc_number: str = "178"
    ) -> None:
        """Test authenticated access to one IDoc."""

        result = self.get_idoc_details(idoc_number)
        print("Authenticated IDoc request succeeded.")
        print("Response:", json.dumps(result, indent=2)[:3000])

    def _get_mock_idocs(self) -> list[dict[str, Any]]:
        """Load development records from the local JSON file."""

        path = Path(MOCK_IDOC_FILE)

        if not path.exists():
            raise FileNotFoundError(
                f"Mock IDoc file not found: {path}"
            )

        with path.open("r", encoding="utf-8") as file:
            records = json.load(file)

        if not isinstance(records, list):
            raise ValueError("Mock IDoc data must be a JSON list.")

        logger.info(
            "Loaded %d IDoc records from mock data",
            len(records),
        )
        return records
