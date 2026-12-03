
import os
from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential
from azure.search.documents.indexes import SearchIndexClient

load_dotenv()

endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
api_key = os.getenv("AZURE_SEARCH_API_KEY")

if not endpoint or not api_key:
    raise ValueError("Azure Search endpoint or API key is missing from .env")

try:
    client = SearchIndexClient(
        endpoint=endpoint,
        credential=AzureKeyCredential(api_key)
    )

    indexes = list(client.list_index_names())

    print("Azure AI Search connection successful!")
    print("Existing indexes:", indexes)

except Exception as e:
    print("Azure AI Search connection failed!")
    print("Error:", e)
