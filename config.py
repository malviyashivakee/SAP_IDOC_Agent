
import os
from pathlib import Path

from dotenv import load_dotenv

# Project root: SAP_IDOC_Agent/
BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

SAP_BASE_URL = os.getenv(
    "SAP_BASE_URL",
    "https://api-dev.envalior.com/gateway/OperationsAI/1.0",
).rstrip("/")

SAP_TOKEN_URL = os.getenv(
    "SAP_TOKEN_URL",
    "https://api-dev.envalior.com/invoke/pub.apigateway.oauth2/getAccessToken",
)

SAP_CLIENT_ID = os.getenv("SAP_CLIENT_ID", "")
SAP_CLIENT_SECRET = os.getenv("SAP_CLIENT_SECRET", "")
SAP_TOKEN_URL = os.getenv("SAP_TOKEN_URL", "")

# Application settings
APP_NAME = "SAP_IDOC_Agent"
APP_ENV = os.getenv("APP_ENV", "development")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Pooling Agent settings
IDOC_STATUS_TO_FETCH = os.getenv("IDOC_STATUS_TO_FETCH", "51")
IDOC_DATA_SOURCE = os.getenv("IDOC_DATA_SOURCE", "mock").lower()

# Polling intervals, in minutes.
# These are configuration values; scheduling will be implemented separately.
POLL_INTERVAL_MINUTES = int(
    os.getenv("POLL_INTERVAL_MINUTES", "120")
)

# Local mock data file
MOCK_IDOC_FILE = BASE_DIR / "data" / "mock_idocs.json"

# Validate supported modes
if IDOC_DATA_SOURCE not in {"mock", "sap"}:
    raise ValueError(
        "IDOC_DATA_SOURCE must be either 'mock' or 'sap'."
    )

AZURE_SEARCH_ENDPOINT = os.getenv("AZURE_SEARCH_ENDPOINT")
AZURE_SEARCH_API_KEY = os.getenv("AZURE_SEARCH_API_KEY")

if not AZURE_SEARCH_ENDPOINT or not AZURE_SEARCH_API_KEY:
    raise ValueError(
        "Azure AI Search configuration missing from .env"
    )
