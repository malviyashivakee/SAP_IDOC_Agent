
from services.word_reader import WordKBReader

reader = WordKBReader()
sections = reader.read_sections()

print("\n========== EXTRACTED SECTIONS ==========")

for section in sections:
    print("\nID:", section["id"])
    print("TITLE:", section["title"])
    print("CONTENT:")
    print(section["content"])
    print("-" * 60)
