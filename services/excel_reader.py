
from pathlib import Path
import pandas as pd


class ExcelIDocReader:

    def __init__(self, file_path=None, sheet_name=0):
        project_root = Path(__file__).resolve().parents[1]
        data_folder = project_root / "data"

        if file_path is None:
            excel_files = list(data_folder.glob("*.xlsx"))

            if len(excel_files) != 1:
                raise FileNotFoundError(
                    f"Expected exactly one Excel file in {data_folder}, "
                    f"but found {len(excel_files)}"
                )

            file_path = excel_files[0]

        self.file_path = Path(file_path)
        self.sheet_name = sheet_name

    def read_idocs(self):

        if not self.file_path.exists():
            raise FileNotFoundError(
                f"Excel file not found: {self.file_path}"
            )

        df = pd.read_excel(
            self.file_path,
            sheet_name=self.sheet_name,
            dtype=str
        )

        # Normalize column names
        df.columns = df.columns.str.strip()

        # Convert empty cells and NaN values to None
        df = df.astype(object).where(pd.notna(df), None)

        # Convert Excel rows into Python dictionaries
        records = df.to_dict(orient="records")

        print(f"Loaded {len(records)} IDoc records from Excel.")

        return records
