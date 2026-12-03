
from typing import Any

from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient

from config import AZURE_SEARCH_ENDPOINT, AZURE_SEARCH_API_KEY


class RootCauseAgent:

    def __init__(self):
        self.search_client = SearchClient(
            endpoint=AZURE_SEARCH_ENDPOINT,
            index_name="sap-idoc-kb-index",
            credential=AzureKeyCredential(AZURE_SEARCH_API_KEY)
        )

    def retrieve_knowledge(self, query: str) -> list[dict[str, Any]]:
        """Retrieve relevant KB sections for an IDoc failure."""

        results = self.search_client.search(
            search_text=query,
            search_fields=["title", "content"],
            top=5
        )

        knowledge_sections = []

        for result in results:
            knowledge_sections.append({
                "id": result["id"],
                "title": result["title"],
                "content": result["content"]
            })

        return knowledge_sections


if __name__ == "__main__":

    agent = RootCauseAgent()

    query = "Plant data cannot be empty"

    sections = agent.retrieve_knowledge(query)

    print(f"\nRetrieved {len(sections)} KB sections.")

    for section in sections:
        print("\nSection:", section["title"])
        print("Content:", section["content"])
