from fastapi import FastAPI, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from app.services.excel_service import ExcelService
from fastapi.responses import StreamingResponse
import io


app = FastAPI()

origins = [
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

service = ExcelService()


@app.post("/analyze")
async def analyze_excel(file: UploadFile):
    return await service.process_excel(file)


@app.post("/excel/operate-column")
async def operate_column(payload: dict):
    return service.operate_column(
        sheet_name=payload["sheet_name"],
        left_column=payload["left_column"],
        operator=payload["operator"],
        right_column=payload.get("right_column"),
        right_value=payload.get("right_value"),
        new_column_name=payload["new_column_name"],
        insert_after=payload.get("insert_after")
    )

@app.post("/excel/delete")
async def delete_rows_or_columns(payload: dict):
    if "sheet_name" not in payload or "action" not in payload:
        raise ValueError("Payload incompleto")
    return service.delete_rows_or_columns(payload)

@app.post("/excel/clean")
async def clean_sheet(payload: dict):
    return service.clean_sheet(payload)


@app.post("/excel/download")
async def download_excel(payload: dict):
    buffer, filename = service.export_excel(
        sheets_to_export=payload["sheets"],
        filename=payload["filename"]
    )

    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}.xlsx"'
        },
    )
