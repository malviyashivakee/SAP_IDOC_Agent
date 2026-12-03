
from pathlib import Path
import re

from docx import Document


class WordKBReader:

    def __init__(self, file_path=None):
        project_root = Path(__file__).resolve().parents[1]
        kb_folder = project_root / "knowledge base"

        if file_path is None:
            word_files = list(kb_folder.glob("*.docx"))

            if len(word_files) != 1:
                raise FileNotFoundError(
                    f"Expected exactly one Word document in {kb_folder}, "
                    f"but found {len(word_files)}"
                )

            file_path = word_files[0]

        self.file_path = Path(file_path)

    def read_sections(self):
        if not self.file_path.exists():
            raise FileNotFoundError(
                f"Word document not found: {self.file_path}"
            )

        document = Document(self.file_path)

        sections = []
        current_title = "Overview"
        current_content = []

        def save_section():
            content = "\n".join(current_content).strip()

            if content:
                section_id = (
                    "kb_" +
                    re.sub(
                        r"[^a-z0-9]+",
                        "_",
                        current_title.lower()
                    ).strip("_")
                )

                sections.append({
                    "id": section_id,
                    "title": current_title,
                    "content": content
                })

        for paragraph in document.paragraphs:
            text = paragraph.text.strip()

            if not text:
                continue

            # Identify major troubleshooting headings
            is_major_heading = bool(
                re.match(
                    r"^(Step\s+\d+\s*:|Expected Outcome\b)",
                    text,
                    re.IGNORECASE
                )
            )

            if is_major_heading:
                save_section()
                current_title = text
                current_content = []
            else:
                current_content.append(text)

        save_section()

        # Extract tables as a separate searchable section
        table_content = []

        for table in document.tables:
            for row in table.rows:
                row_text = " | ".join(
                    cell.text.strip() for cell in row.cells
                )

                if row_text.strip():
                    table_content.append(row_text)

        if table_content:
            sections.append({
                "id": "kb_sap_field_reference",
                "title": "SAP Field Reference",
                "content": "\n".join(table_content)
            })

        print(f"Successfully extracted {len(sections)} KB sections.")

        for section in sections:
            print(
                f"{section['id']} | "
                f"{len(section['content'])} characters"
            )

        return sections

    def read_document(self):
        sections = self.read_sections()

        return "\n\n".join(
            section["title"] + "\n" + section["content"]
            for section in sections
        )


if __name__ == "__main__":
    reader = WordKBReader()
    reader.read_sections()
