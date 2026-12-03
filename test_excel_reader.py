
from services.excel_reader import ExcelIDocReader

reader = ExcelIDocReader()
idocs = reader.read_idocs()

print("\nFirst 3 records:")
for idoc in idocs[:3]:
    print(idoc)

print("\nTotal records:", len(idocs))
