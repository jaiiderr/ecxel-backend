import io
import pandas as pd


class ExportExcelModel:
    def __init__(self, sheets: dict, sheets_to_export: list[str], filename: str):
        self.sheets = sheets
        self.sheets_to_export = sheets_to_export
        self.filename = filename

    def execute(self):
        output = io.BytesIO()

        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            for sheet_name in self.sheets_to_export:
                if sheet_name in self.sheets:
                    self.sheets[sheet_name].to_excel(
                        writer,
                        sheet_name=sheet_name,
                        index=False
                    )

        output.seek(0)
        return output, self.filename
