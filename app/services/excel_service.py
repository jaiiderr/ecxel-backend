import pandas as pd
import io
import math

from app.models.unique_values_model import UniqueValuesModel
from app.models.clean_data_model import CleanDataModel
from app.models.column_operation_model import ColumnOperationModel
from app.models.delete_rows_columns_model import DeleteRowsColumnsModel
from app.models.export_excel_model import ExportExcelModel





# =========================
# UTILIDAD
# =========================

def clean_dict(obj):
    if isinstance(obj, dict):
        return {k: clean_dict(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_dict(v) for v in obj]
    elif isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return obj
    else:
        return obj


def build_sheet_info(df: pd.DataFrame, sheet_name: str) -> dict:
    filled_cells = int(df.count().sum())
    total_cells = df.shape[0] * df.shape[1]
    empty_cells = total_cells - filled_cells

    empty_by_column = df.isna().sum().to_dict()
    empty_percentage_by_column = {
        col: round((count / df.shape[0] * 100), 2)
        for col, count in empty_by_column.items()
    }
    columns_with_empty = {col: count for col, count in empty_by_column.items() if count > 0}

    dtypes = df.dtypes.apply(lambda x: x.name).to_dict()

    duplicated_rows = int(df.duplicated().sum())

    numeric_summary = (
        df.describe().to_dict()
        if not df.select_dtypes(include="number").empty
        else {}
    )

    max_text_length = {
        col: int(df[col].astype(str).map(len).max())
        for col in df.select_dtypes(include="object").columns
    }

    preview_rows = df.head(5).to_dict(orient="records")

    unique_model = UniqueValuesModel(df)
    unique_data = unique_model.build()


    return {
        "name": sheet_name,
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "filledCells": filled_cells,
        "emptyCells": empty_cells,
        "emptyPercentageByColumn": empty_percentage_by_column,
        "columnsWithEmpty": columns_with_empty,
        "dataTypes": dtypes,
        "uniqueValues": unique_data["uniqueValues"],
        "uniqueValuesList": unique_data["uniqueValuesList"],
        "duplicatedRows": duplicated_rows,
        "numericSummary": numeric_summary,
        "maxTextLength": max_text_length,
        "preview": preview_rows
    }


class ExcelService:
    def __init__(self):
        # Guardamos el excel en memoria
        self.file_name = None
        self.file_size = None
        self.sheets: dict[str, pd.DataFrame] = {}

    async def process_excel(self, file):
        content = await file.read()
        self.file_size = len(content)
        self.file_name = file.filename

        excel_file = pd.ExcelFile(io.BytesIO(content))
        self.sheets.clear()

        sheets_info = []

        for sheet_name in excel_file.sheet_names:
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            self.sheets[sheet_name] = df
            sheets_info.append(build_sheet_info(df, sheet_name))

        return clean_dict({
            "file_name": self.file_name,
            "file_size": self.file_size,
            "sheets": sheets_info
        })

    def operate_column(
        self,
        sheet_name: str,
        left_column: str,
        operator: str,
        right_column: str | None = None,
        right_value: float | None = None,
        new_column_name: str = "resultado",
        insert_after: str | None = None
    ):
        if sheet_name not in self.sheets:
            raise ValueError("Hoja no encontrada")

        df = self.sheets[sheet_name]

        operation_model = ColumnOperationModel(
            df=df,
            left_column=left_column,
            operator=operator,
            right_column=right_column,
            right_value=right_value,
            new_column_name=new_column_name,
            insert_after=insert_after
        )

        updated_df, error_count = operation_model.execute()

        self.sheets[sheet_name] = updated_df

        sheet_info = build_sheet_info(updated_df, sheet_name)

        return clean_dict({
            "success": True,
            "errors": error_count,
            "sheet": sheet_info
        })

    def export_excel(self, sheets_to_export: list[str], filename: str):
        export_model = ExportExcelModel(
            sheets=self.sheets,
            sheets_to_export=sheets_to_export,
            filename=filename
        )

        return export_model.execute()

    
    def delete_rows_or_columns(self, payload: dict):
        sheet_name = payload["sheet_name"]

        if sheet_name not in self.sheets:
            raise ValueError("Hoja no encontrada")

        df = self.sheets[sheet_name]

        delete_model = DeleteRowsColumnsModel(df, payload)
        updated_df, deleted_count = delete_model.execute()

        self.sheets[sheet_name] = updated_df

        sheet_info = build_sheet_info(updated_df, sheet_name)

        return clean_dict({
            "success": True,
            "deleted": deleted_count,
            "sheet": sheet_info
        })



    
    def clean_sheet(self, payload: dict):
        sheet_name = payload["sheet_name"]

        if sheet_name not in self.sheets:
            raise ValueError("Hoja no encontrada")

        df = self.sheets[sheet_name]

        clean_model = CleanDataModel(df, payload)
        cleaned_df, report = clean_model.execute()

        self.sheets[sheet_name] = cleaned_df

        sheet_info = build_sheet_info(cleaned_df, sheet_name)

        return clean_dict({
            "success": True,
            "report": report,
            "sheet": sheet_info
        })
