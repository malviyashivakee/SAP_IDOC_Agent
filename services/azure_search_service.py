
import os

from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SimpleField,
    SearchableField,
    SearchFieldDataType,
)

from services.word_reader import WordKBReader

load_dotenv()


class AzureSearchService:

    def __init__(self):
        endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
        api_key = os.getenv("AZURE_SEARCH_API_KEY")

        if not endpoint or not api_key:
            raise ValueError(
                "Azure Search endpoint or API key is missing from .env"
            )

        self.credential = AzureKeyCredential(api_key)
        self.endpoint = endpoint
        self.index_name = "sap-idoc-kb-index"

        self.index_client = SearchIndexClient(
            endpoint=endpoint,
            credential=self.credential
        )

        self.search_client = SearchClient(
            endpoint=endpoint,
            index_name=self.index_name,
            credential=self.credential
        )

    def create_kb_index(self):

        fields = [
            SimpleField(
                name="id",
                type=SearchFieldDataType.String,
                key=True
            ),
            SearchableField(
                name="title",
                type=SearchFieldDataType.String
            ),
            SearchableField(
                name="scenario",
                type=SearchFieldDataType.String
            ),
            SearchableField(
                name="content",
                type=SearchFieldDataType.String
            ),
            SearchableField(
                name="sap_fields",
                type=SearchFieldDataType.String
            ),
        ]

        index = SearchIndex(
            name=self.index_name,
            fields=fields
        )

        self.index_client.create_or_update_index(index)

        print(
            f"Azure AI Search index '{self.index_name}' created successfully!"
        )

    def upload_kb_sections(self):

        reader = WordKBReader()
        sections = reader.read_sections()

        if not sections:
            raise ValueError("No KB sections found to upload.")

        kb_records = []

        for section in sections:

            record = {
                "id": section["id"],
                "title": section["title"],
                "scenario": "Plant data cannot be empty",
                "content": section["content"],
                "sap_fields": (
                    section["content"]
                    if section["id"] == "kb_sap_field_reference"
                    else ""
                )
            }

            kb_records.append(record)

        print(f"\nUploading {len(kb_records)} KB sections...")

        results = self.search_client.upload_documents(
            documents=kb_records
        )

        successful_uploads = 0

        for result in results:

            if result.succeeded:
                successful_uploads += 1
                print(f"Uploaded successfully: {result.key}")
            else:
                print(
                    f"Upload failed: {result.key} - "
                    f"{result.error_message}"
                )

        print(
            f"\nUpload summary: {successful_uploads}/"
            f"{len(kb_records)} sections uploaded."
        )

        # Remove the old single-document record only
        # after every new section has uploaded successfully.

        if successful_uploads == len(kb_records):

            old_record = {
                "id": "kb_plant_data_missing"
            }

            delete_result = self.search_client.delete_documents(
                documents=[old_record]
            )

            for result in delete_result:
                if result.succeeded:
                    print("Old single-document KB record deleted.")
                else:
                    print(
                        "Could not delete old KB record: "
                        f"{result.error_message}"
                    )

        else:
            print(
                "Old KB record retained because some section "
                "uploads failed. Please investigate before retrying."
            )


if __name__ == "__main__":
    service = AzureSearchService()
    service.upload_kb_sections()
