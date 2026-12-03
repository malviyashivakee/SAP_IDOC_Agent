
import os

from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient

load_dotenv()


def test_kb_search():

    search_client = SearchClient(
        endpoint=os.getenv("AZURE_SEARCH_ENDPOINT"),
        index_name="sap-idoc-kb-index",
        credential=AzureKeyCredential(
            os.getenv("AZURE_SEARCH_API_KEY")
        )
    )

    query = "Area Owner is not maintained in Functional Location Classification"

    print(f"\nSearching KB for: {query}\n")

    results = search_client.search(
        search_text=query,
        search_fields=["title", "content"],
        top=5
    )

    found = False

    for result in results:
        found = True

        print("\n========== MATCHED SECTION ==========")
        print("ID:", result["id"])
        print("Title:", result["title"])
        print("Content:", result["content"])
        print("====================================")

    if not found:
        print("No matching KB sections found.")


if __name__ == "__main__":
    test_kb_search()
