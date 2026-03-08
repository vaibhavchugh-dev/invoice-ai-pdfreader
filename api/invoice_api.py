from fastapi import FastAPI, UploadFile
from ai_service.invoice_parser import parse_invoice

app = FastAPI()

@app.post("/invoice/extract")

async def extract_invoice(file: UploadFile):

    path = f"temp/{file.filename}"

    with open(path, "wb") as f:
        f.write(await file.read())

    result = parse_invoice(path)

    return result