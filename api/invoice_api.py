from fastapi import FastAPI, UploadFile
from ai_service.invoice_parser import parse_invoice

app = FastAPI()

@app.post("/invoice/extract")
async def extract(file: UploadFile):

    content = await file.read()
    path = "temp_invoice.txt"

    with open(path, "wb") as f:
        f.write(content)

    result = parse_invoice(path)

    return result