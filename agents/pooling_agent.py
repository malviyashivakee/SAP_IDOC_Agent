
from typing import Any

from config import IDOC_STATUS_TO_FETCH
from logger import get_logger
from services.excel_reader import ExcelIDocReader

logger = get_logger("pooling_agent")


class PoolingAgent:
    """Reads dummy records from Excel and selects failed records."""

    def __init__(self) -> None:
        self.excel_reader = ExcelIDocReader()

    def fetch_failed_idocs(self) -> list[dict[str, Any]]:
        """Return records matching the configured failure status."""

        records = self.excel_reader.read_idocs()
        failed_records = []
        seen_record_ids = set()

        for record in records:
            if not isinstance(record, dict):
                logger.warning("Skipping malformed record")
                continue

            record_id = record.get("Title")
            status = str(record.get("Status") or "").strip()

            if not record_id:
                logger.warning("Skipping record without a Title")
                continue

            if status != IDOC_STATUS_TO_FETCH:
                continue

            if record_id in seen_record_ids:
                logger.warning("Skipping duplicate record: %s", record_id)
                continue

            seen_record_ids.add(record_id)

            normalized_record = {
                "record_id": record_id,
                "status": status,
                "created_on": record.get("Created On"),
                "error_message": record.get("Status Text"),
                "notification_no": record.get("Notification No"),
                "functional_location": record.get("Functional Location"),
                "remarks": record.get("Unite Remarks"),
            }

            failed_records.append(normalized_record)

        logger.info(
            "Retrieved %d records; selected %d failed records with status %s",
            len(records),
            len(failed_records),
            IDOC_STATUS_TO_FETCH,
        )

        return failed_records


if __name__ == "__main__":
    agent = PoolingAgent()
    failed_records = agent.fetch_failed_idocs()

    print(f"\nFailed record count: {len(failed_records)}")

    for record in failed_records:
        print(
            record["record_id"],
            record["status"],
            record.get("error_message", ""),
        )
